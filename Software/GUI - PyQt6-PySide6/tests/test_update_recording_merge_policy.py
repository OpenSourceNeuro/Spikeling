"""Updates may create recording roots, never import members into them."""
import hashlib
import json
import zipfile

import pytest
from spikeling_gui.updates import data_merge as merge, installer, transaction as tx


ROOTS = ('Recordings', 'Data/Recordings')


def put(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)


def snapshot(folder):
    return {p.relative_to(folder).as_posix(): (None if p.is_dir() else p.read_bytes())
            for p in folder.rglob('*')}


def stage(tmp_path, monkeypatch, incoming):
    root = tmp_path / 'install'
    root.mkdir(exist_ok=True)
    put(root / 'Spikeling.exe', b'old executable')
    archive = tmp_path / 'release.zip'
    with zipfile.ZipFile(archive, 'w') as bundle:
        bundle.writestr('Spikeling.exe', b'new executable')
        bundle.writestr('Data/Neurons/new.csv', b'distributed neuron')
        bundle.writestr('Data/Stimuli/new.csv', b'distributed stimulus')
        bundle.writestr('Data/Tutorials/example.csv', b'distributed teaching data')
        for name, content in incoming.items():
            bundle.writestr(name, content)
    raw = archive.read_bytes()
    monkeypatch.setattr(installer, 'is_frozen', lambda: True)
    monkeypatch.setattr(installer, 'host_platform_key', lambda: 'Windows')
    transaction, plan = installer.prepare_verified_update(tx.VerifiedArchive(
        archive, hashlib.sha256(raw).hexdigest(), len(raw), 'v99.0.0'), root)
    return root, transaction, plan


def check_merge(root, transaction, plan, recording_root):
    before = snapshot(root / recording_root)
    payload = plan.payload_dir / recording_root
    incoming = snapshot(payload)
    assert incoming  # verify these are actual staged archive members
    merge.merge_verified_data(transaction)
    assert snapshot(root / recording_root) == before
    assert snapshot(payload) == incoming  # retain verified staged evidence
    assert transaction.read()['state'] == 'DATA_MERGED'
    assert (root / 'Spikeling.exe').read_bytes() == b'old executable'
    assert (root / 'Data/Neurons/new.csv').read_bytes() == b'distributed neuron'
    assert (root / 'Data/Stimuli/new.csv').read_bytes() == b'distributed stimulus'
    assert (root / 'Data/Tutorials/example.csv').read_bytes() == b'distributed teaching data'
    records = [json.loads(line) for line in
               (transaction.lock_dir / merge.MERGE_LOG).read_text().splitlines()]
    exclusions = [r for r in records if r['event'] == 'excluded']
    assert {r['path'] for r in exclusions} == {
        f'{recording_root}/{path}' for path in incoming}
    assert all(r['event'] == 'excluded' for r in records
               if r['path'].startswith(recording_root + '/'))
    assert all(r['sha256'] == hashlib.sha256(incoming[r['path'][len(recording_root)+1:]]).hexdigest()
               for r in exclusions if r['kind'] == 'file')


@pytest.mark.parametrize('recording_root', ROOTS)
@pytest.mark.parametrize('timing', ['before-staging', 'after-staging'])
@pytest.mark.parametrize('user_files,release_files', [
    ({'capture.csv': b'user samples'}, {'capture.metadata.json': b'unrelated metadata'}),
    ({'capture.metadata.json': b'user metadata'}, {'capture.csv': b'unrelated samples'}),
    ({'nested/capture.csv': b'user samples', 'nested/capture_frames.csv': b'user frames'},
     {'nested/capture_meta.json': b'unrelated metadata'}),
    ({'complete.spikeling/manifest.json': b'user manifest'},
     {'complete.spikeling/foreign.json': b'foreign member'}),
    ({'capture.spikeling.123.partial/failure.json': b'user failure'},
     {'capture.spikeling.123.partial/foreign.bin': b'foreign member',
      'capture.spikeling/manifest.json': b'conflicting completed session'}),
], ids=['missing-sidecar', 'missing-csv', 'imaging-set', 'session', 'partial-session'])
def test_recording_set_is_not_extended(tmp_path, monkeypatch, recording_root, timing,
                                       user_files, release_files):
    root = tmp_path / 'install'
    if timing == 'before-staging':
        for path, content in user_files.items():
            put(root / recording_root / path, content)
    root, transaction, plan = stage(tmp_path, monkeypatch, {
        f'{recording_root}/{path}': content for path, content in release_files.items()})
    if timing == 'after-staging':
        for path, content in user_files.items():
            put(root / recording_root / path, content)
    check_merge(root, transaction, plan, recording_root)


@pytest.mark.parametrize('recording_root', ROOTS)
def test_missing_root_created_but_no_recordings_imported(tmp_path, monkeypatch, recording_root):
    root, transaction, plan = stage(tmp_path, monkeypatch, {
        f'{recording_root}/sample.csv': b'distributed recording',
        f'{recording_root}/sample.metadata.json': b'distributed metadata',
        f'{recording_root}/nested/empty/': b'',
        f'{recording_root}/new.spikeling/manifest.json': b'distributed session'})
    assert not (root / recording_root).exists()
    check_merge(root, transaction, plan, recording_root)
    assert (root / recording_root).is_dir()
    assert not list((root / recording_root).iterdir())


@pytest.mark.parametrize('recording_root', ROOTS)
def test_root_conflict_refused_before_any_writes(tmp_path, monkeypatch, recording_root):
    root, transaction, _ = stage(tmp_path, monkeypatch, {f'{recording_root}/x.csv': b'data'})
    put(root / recording_root, b'not a directory')
    with pytest.raises(tx.TransactionError, match='Data type conflict'):
        merge.merge_verified_data(transaction)
    assert transaction.read()['state'] == 'STAGED'
    assert not (root / 'Data/Neurons/new.csv').exists()
    assert (root / recording_root).read_bytes() == b'not a directory'


@pytest.mark.parametrize('recording_root', ROOTS)
def test_recording_content_not_traversed(tmp_path, monkeypatch, recording_root):
    root, transaction, plan = stage(tmp_path, monkeypatch, {
        f'{recording_root}/nested/x.csv': b'incoming data',
        f'{recording_root}/capture.csv': b'incoming data'})
    # File/directory conflicts inside excluded roots do not block an update.
    put(root / recording_root / 'nested', b'private file')
    (root / recording_root / 'capture.csv').mkdir()
    original = merge._destination_kind
    def no_traversal(directory, relative):
        assert not relative.as_posix().startswith(recording_root + '/')
        return original(directory, relative)
    monkeypatch.setattr(merge, '_destination_kind', no_traversal)
    check_merge(root, transaction, plan, recording_root)


@pytest.mark.parametrize('recording_root', ROOTS)
def test_excluded_staged_contents_still_verified(tmp_path, monkeypatch, recording_root):
    root, transaction, plan = stage(tmp_path, monkeypatch, {f'{recording_root}/x.csv': b'data'})
    (plan.payload_dir / recording_root / 'x.csv').write_bytes(b'tampered')
    with pytest.raises(tx.TransactionError, match='differs from verified inventory'):
        merge.merge_verified_data(transaction)
    assert transaction.read()['state'] == 'STAGED'
    assert not (root / 'Data/Neurons/new.csv').exists()
    assert not (root / recording_root).exists()


@pytest.mark.parametrize('recording_root', ROOTS)
def test_redirected_root_refused(tmp_path, monkeypatch, recording_root):
    root, transaction, _ = stage(tmp_path, monkeypatch, {f'{recording_root}/x.csv': b'data'})
    outside = tmp_path / 'outside'
    outside.mkdir()
    path = root / recording_root
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        path.symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip('Directory symlinks unavailable')
    with pytest.raises(tx.TransactionError, match='Redirected data path'):
        merge.merge_verified_data(transaction)
    assert transaction.read()['state'] == 'STAGED'
    assert not list(outside.iterdir())
    assert not (root / 'Data/Neurons/new.csv').exists()
