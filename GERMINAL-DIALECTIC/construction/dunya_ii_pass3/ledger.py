"""Pass 3 SQLite schema-level writer exclusion, SOURCE_SEAL support, and BaseException-safe rollback."""
from contextlib import contextmanager
import json
from um_sorok_organism.storage import Conflict, ResearchLedger
from um_sorok_organism.types import digest

AUTH = 'DUNYA_II_PASS3_V1'
NO_TICKET = f"NOT EXISTS(SELECT 1 FROM dunya_writer WHERE authority='{AUTH}')"
BAD_WORLD = f"json_extract(NEW.body,'$.engine_authority') IS NOT '{AUTH}'"

BAD_EVENT = f"""{NO_TICKET}
 OR NOT EXISTS(SELECT 1 FROM worlds WHERE id=NEW.world_id
                  AND json_extract(body,'$.engine_authority')='{AUTH}')
 OR (json_extract(NEW.payload,'$.payload.engine_authority') IS NOT '{AUTH}'
     AND NOT (NEW.kind='INITIALIZATION' AND NEW.previous_hash='GENESIS'
       AND json_extract(NEW.payload,'$.kind') IS 'INITIALIZATION'
       AND json_type(NEW.payload,'$.payload.engine_authority') IS NULL
       AND NOT EXISTS(SELECT 1 FROM events))
     AND NOT (NEW.kind='SOURCE_SEAL' AND NEW.actor_id IS NULL
       AND json_extract(NEW.payload,'$.kind') IS 'SOURCE_SEAL'
       AND json_type(NEW.payload,'$.payload.engine_authority') IS NULL
       AND EXISTS(SELECT 1 FROM source_seals
                  WHERE id=json_extract(NEW.payload,'$.payload.source_id')))
     AND NOT (NEW.kind='FAMILY_EXISTING_COUNTERPART_BOUND'
       AND json_extract(NEW.payload,'$.kind') IS 'FAMILY_EXISTING_COUNTERPART_BOUND'
       AND json_type(NEW.payload,'$.payload.engine_authority') IS NULL
       AND EXISTS(SELECT 1 FROM source_seals
                  WHERE id=json_extract(NEW.payload,'$.payload.family_genesis.source_seal_id')
                  AND type='FICTIONAL_FAMILY_PATHWAY_CANDIDATES')))"""


def guard(name, operation, condition=None):
    when = f' WHEN {condition}' if condition else ''
    return (
        f"CREATE TRIGGER {name} BEFORE {operation}{when} "
        "BEGIN SELECT RAISE(ABORT,'ENGINE_AUTHORITY_CONFLICT'); END"
    )


SCHEMA = {
    'dunya_writer': 'CREATE TABLE dunya_writer(slot INTEGER PRIMARY KEY CHECK(slot=1), authority TEXT NOT NULL)',
    'dunya_event': guard('dunya_event', 'INSERT ON events', BAD_EVENT),
    'dunya_event_no_update': guard('dunya_event_no_update', 'UPDATE ON events'),
    'dunya_event_no_delete': guard('dunya_event_no_delete', 'DELETE ON events'),
    'dunya_genesis': guard('dunya_genesis', 'INSERT ON worlds', f'{NO_TICKET} OR {BAD_WORLD}'),
    'dunya_update': guard(
        'dunya_update',
        'UPDATE ON worlds',
        f"{NO_TICKET} OR {BAD_WORLD} OR json_extract(OLD.body,'$.engine_authority') IS NOT '{AUTH}'",
    ),
    'dunya_world_no_delete': guard('dunya_world_no_delete', 'DELETE ON worlds'),
    'dunya_actor_insert': guard('dunya_actor_insert', 'INSERT ON actors', NO_TICKET),
    'dunya_actor': guard('dunya_actor', 'UPDATE ON actors', NO_TICKET),
    'dunya_actor_no_delete': guard('dunya_actor_no_delete', 'DELETE ON actors'),
    'dunya_seal_insert': guard('dunya_seal_insert', 'INSERT ON source_seals', NO_TICKET),
    'dunya_seal_no_update': guard('dunya_seal_no_update', 'UPDATE ON source_seals'),
    'dunya_seal_no_delete': guard('dunya_seal_no_delete', 'DELETE ON source_seals'),
    'dunya_constraint_no_insert': guard('dunya_constraint_no_insert', 'INSERT ON constraints'),
    'dunya_constraint_no_update': guard('dunya_constraint_no_update', 'UPDATE ON constraints'),
    'dunya_constraint_no_delete': guard('dunya_constraint_no_delete', 'DELETE ON constraints'),
    'dunya_nonce': """CREATE UNIQUE INDEX dunya_nonce ON events(
json_extract(payload,'$.payload.retry.nonce')) WHERE json_type(payload,'$.payload.retry.nonce')='text'""",
}


class Ledger(ResearchLedger):
    def __init__(self, path):
        super().__init__(path)
        try:
            with self._bootstrap_tx():
                if not self.conn.execute('SELECT 1 FROM worlds').fetchone():
                    for name, sql in SCHEMA.items():
                        if not self.definition(name):
                            self.conn.execute(sql)
                self.validate_binding()
        except BaseException:
            self.close()
            raise

    @contextmanager
    def _bootstrap_tx(self):
        with self.lock:
            self.conn.execute('BEGIN IMMEDIATE')
            try:
                yield
                self.conn.execute('COMMIT')
            except BaseException:
                if self.conn.in_transaction:
                    self.conn.execute('ROLLBACK')
                raise

    def definition(self, name):
        return self.conn.execute('SELECT sql FROM sqlite_master WHERE name=?', (name,)).fetchone()

    def validate_binding(self):
        if any(self.definition(k) != (v,) for k, v in SCHEMA.items()):
            raise Conflict('UNCLAIMED_OR_CHANGED_SCHEMA')
        if self.conn.execute(
            "SELECT 1 FROM worlds WHERE json_extract(body,'$.engine_authority') IS NOT ?",
            (AUTH,),
        ).fetchone():
            raise Conflict('ENGINE_AUTHORITY_CONFLICT')
        if self.conn.execute('SELECT 1 FROM dunya_writer').fetchone():
            raise Conflict('STALE_WRITER_TICKET')

    @contextmanager
    def tx(self):
        with self.lock:
            self.conn.execute('BEGIN IMMEDIATE')
            try:
                self.validate_binding()
                self.conn.execute('INSERT INTO dunya_writer VALUES(1,?)', (AUTH,))
                yield
                self.conn.execute('DELETE FROM dunya_writer')
                self.conn.execute('COMMIT')
            except BaseException:
                if self.conn.in_transaction:
                    self.conn.execute('ROLLBACK')
                raise

    def commit(self, wid, expected_world, world, actors, actor_versions, kind, actor_id, payload, **kwargs):
        if payload.get('engine_authority', AUTH) != AUTH:
            raise Conflict('WRONG_EVENT_AUTHORITY')
        enriched = (
            dict(payload)
            if kind == 'FAMILY_EXISTING_COUNTERPART_BOUND'
            else dict(payload, engine_authority=AUTH)
        )
        return super().commit(
            wid, expected_world, world, actors, actor_versions, kind, actor_id, enriched, **kwargs
        )

    def lookup(self, request):
        if not request:
            return None
        row = self.conn.execute(
            """SELECT eid,payload FROM events
            WHERE json_type(payload,'$.payload.retry.nonce')='text'
            AND json_extract(payload,'$.payload.retry.nonce')=?""",
            (request['nonce'],),
        ).fetchone()
        if row:
            self.validate_binding()
            if not self.verify_chain()['valid']:
                raise Conflict('INVALID_RETRY_HISTORY')
            data = json.loads(row[1])['payload']
            if data['retry'] != request:
                raise Conflict('NONCE_INPUT_CONFLICT')
            return dict(data['summary'], event_ref=row[0], receipt=row[0])
        return None


def request_for(nonce, operation, inputs):
    if nonce is None:
        return None
    if not isinstance(nonce, str) or not nonce.strip():
        raise ValueError('EMPTY_NONCE')
    return dict(nonce=nonce, operation=operation, input_digest=digest(inputs))
