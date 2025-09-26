"""Clear tempalte caching."""
from django.shortcuts import redirect
from django.core.cache import cache
from django.core import management
from django.contrib import messages
from django.urls import reverse
from django.http import HttpResponse


def clear_cache(request):
    """Simple function to clear template caching."""
    cache.clear()
    messages.success(request, "Template cache cleared.")

    previous = request.META.get('HTTP_REFERER', None)
    redirect_to = previous if previous else reverse("wagtailadmin_home")

    return redirect(redirect_to)

def dbbackup(request):
    management.call_command('dbbackup')
    messages.success(request, "Database has been duplicated.")

    return redirect(reverse("wagtailadmin_home"))


def robots(request):
    """Simple function to server robots.txt file"""

    content = """\
user-agent: *
disallow: /logs/
disallow: /sample-data/
disallow: /__pycache__/
disallow: /requirements.txt
disallow: /admin/
"""

    return HttpResponse(content, content_type='text/plain')
