package com.charlestech.ads

import java.util.concurrent.atomic.AtomicBoolean
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.withTimeoutOrNull

interface StartupAdProvider {
    suspend fun load(): Boolean
    suspend fun show(mayShow: () -> Boolean)
    fun cancelPendingLoad()
}

/** Own one instance per process. Call from a resumed Activity lifecycle scope. */
class StartupAdGate {
    private val attempted = AtomicBoolean(false)
    suspend fun run(
        enabled: Boolean,
        providerApproved: Boolean,
        privacyAllowed: Boolean,
        adFreeEdition: Boolean,
        foreground: () -> Boolean,
        provider: StartupAdProvider,
        timeoutMs: Long = 2500
    ) {
        if (!attempted.compareAndSet(false, true)) return
        if (!enabled || !providerApproved || !privacyAllowed ||
            adFreeEdition || !foreground()) return
        val active = AtomicBoolean(true)
        val mayShow = { active.get() && foreground() }
        try {
            val loaded = withTimeoutOrNull(timeoutMs) { provider.load() }
            if (loaded == true && mayShow()) provider.show(mayShow)
        } catch (e: CancellationException) {
            throw e
        } catch (_: Exception) {
            // Fail open.
        } finally {
            active.set(false)
            runCatching { provider.cancelPendingLoad() }
        }
    }
}

class DisabledAdProvider : StartupAdProvider {
    override suspend fun load() = false
    override suspend fun show(mayShow: () -> Boolean) {}
    override fun cancelPendingLoad() {}
}
