"""Offline resource resolution only; model loading and inference stay upstream."""
from pathlib import Path
import sys

sys.path.insert(0, '/opt/medaka/share/taffish')
from resource_validation import catalog, valid_data, verify_root


def resolve_available(model, bundled):
    """Select an exact verified model without downloading or writing any store."""
    shared = Path('/medaka-models')
    members = {}
    if shared.exists() or shared.is_symlink():
        # A corrupt sibling must not be hidden by a valid selected model.
        members = {r['id']: r for r in verify_root(shared.resolve(strict=True))}
    filename = model + '_model_pt.tar.gz'
    builtin = Path(bundled) / filename
    if builtin.exists() or builtin.is_symlink():
        record = catalog()[model]['files'][0]
        if not valid_data(builtin, record):
            raise ValueError('MEDAKA_RESOURCE_ERROR: bundled model identity mismatch: ' + model)
        return str(builtin)
    if model in members:
        return str(shared / model / filename)
    raise ValueError('MEDAKA_RESOURCE_MISSING: ' + model +
                     '; no automatic network download. Prepare it explicitly with '
                     'medaka-models --model ID --allow-network and the documented '
                     'persistent install bind; select that root with '
                     'TAFFISH_MEDAKA_MODEL_PATH, or supply a trusted local model path.')
