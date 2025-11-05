"""gallery-dl GUI package."""

# Always use a lazy import to avoid import-time failures when the gui.main
# module cannot be resolved by some importers or tooling; the real main is
# imported only when this function is called.
def main(*args, **kwargs):
	import importlib
	# perform a package-aware relative import at runtime to avoid static import errors
	module = importlib.import_module('.main', __package__)
	_main = getattr(module, 'main')
	return _main(*args, **kwargs)

__all__ = ["main"]