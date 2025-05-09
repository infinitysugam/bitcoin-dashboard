from django.shortcuts import render

def home(request):
    """Render the home page."""
    return render(request, 'dashboard/home.html')

def health(request):
    """Render the node health page."""
    return render(request, 'dashboard/health.html')

def wallet(request):
    """Render the wallet page."""
    return render(request, 'dashboard/wallet.html')

def explorer(request):
    """Render the block explorer page."""
    return render(request, 'dashboard/explorer.html')

def mempool(request):
    """Render the mempool page."""
    return render(request, 'dashboard/mempool.html')
