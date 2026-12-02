import 'dart:async';

/// Provider adapter must only show ads when [mayShow] returns true.
/// Implement cancellation and use the provider's own dismissal controls.
abstract interface class StartupAdProvider {
  Future<bool> load();
  Future<void> show({required bool Function() mayShow});
  void cancelPendingLoad();
}

class StartupAdGate {
  bool _attempted = false;

  Future<void> run({
    required bool enabled,
    required bool providerApproved,
    required bool privacyAllowed,
    required bool adFreeEdition,
    required StartupAdProvider provider,
    required bool Function() foreground,
    Duration timeout = const Duration(milliseconds: 2500),
  }) async {
    if (_attempted) return;
    _attempted = true;
    if (!enabled || !providerApproved || !privacyAllowed ||
        adFreeEdition || !foreground()) return;
    bool active = true;
    bool mayShow() => active && foreground();
    try {
      final loaded = await provider.load().timeout(timeout, onTimeout: () {
        active = false;
        provider.cancelPendingLoad();
        return false;
      });
      if (loaded && mayShow()) {
        await provider.show(mayShow: mayShow);
      }
    } catch (_) {
      // Advertising failures never block app startup.
    } finally {
      active = false;
      try { provider.cancelPendingLoad(); } catch (_) {}
    }
  }
}

/// Safe disabled adapter; never requests an ad or opens an external URL.
class DisabledAdProvider implements StartupAdProvider {
  @override
  Future<bool> load() async => false;
  @override
  Future<void> show({required bool Function() mayShow}) async {}
  @override
  void cancelPendingLoad() {}
}
