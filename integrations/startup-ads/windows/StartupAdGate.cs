using System;
using System.Threading;
using System.Threading.Tasks;

namespace CharlesTech.Ads;

public interface IStartupAdProvider
{
    Task<bool> LoadAsync(CancellationToken cancellationToken);
    Task ShowAsync(Func<bool> mayShow, CancellationToken cancellationToken);
    void CancelPendingLoad();
}

// Use one instance per application process, called from the UI dispatcher.
public sealed class StartupAdGate
{
    private int attempted;
    public async Task RunAsync(bool enabled, bool providerApproved,
        bool privacyAllowed, bool adFreeEdition, Func<bool> foreground,
        IStartupAdProvider provider, CancellationToken lifetime = default)
    {
        if (Interlocked.Exchange(ref attempted, 1) != 0) return;
        if (!enabled || !providerApproved || !privacyAllowed ||
            adFreeEdition || !foreground() || lifetime.IsCancellationRequested) return;
        using var loadDeadline = CancellationTokenSource.CreateLinkedTokenSource(lifetime);
        loadDeadline.CancelAfter(TimeSpan.FromMilliseconds(2500));
        int active = 1;
        try
        {
            var loaded = await provider.LoadAsync(loadDeadline.Token)
                .WaitAsync(loadDeadline.Token);
            bool MayShow() => Volatile.Read(ref active) == 1 &&
                !lifetime.IsCancellationRequested && foreground();
            if (loaded && MayShow()) await provider.ShowAsync(MayShow, lifetime);
        }
        catch (OperationCanceledException) { }
        catch (Exception) { /* Fail open. */ }
        finally
        {
            Interlocked.Exchange(ref active, 0);
            try { provider.CancelPendingLoad(); } catch (Exception) { }
        }
    }
}

public sealed class DisabledAdProvider : IStartupAdProvider
{
    public Task<bool> LoadAsync(CancellationToken ct) => Task.FromResult(false);
    public Task ShowAsync(Func<bool> mayShow, CancellationToken ct) => Task.CompletedTask;
    public void CancelPendingLoad() { }
}
