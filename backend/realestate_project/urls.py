from pathlib import Path

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import FileResponse, Http404, JsonResponse
from django.urls import include, path, re_path
from django.views.static import serve


FRONTEND_DIST_DIR = Path(settings.BASE_DIR).parent / 'frontend' / 'dist'


def root_view(request):
    """Serve the built React static site if present locally, or an API directory index."""
    dist_index = FRONTEND_DIST_DIR / 'index.html'
    if dist_index.is_file():
        return FileResponse(open(dist_index, 'rb'), content_type='text/html')
    return JsonResponse({
        'service': 'Nelo Real Estates API',
        'status': 'ok',
        'endpoints': {
            'site_settings': '/api/site/',
            'properties': '/api/properties/',
            'agents': '/api/agents/',
            'testimonials': '/api/testimonials/',
            'inquiries': '/api/inquiries/',
            'assistant_chat': '/api/assistant/chat/',
            'register': '/api/auth/register/',
            'login': '/api/auth/login/',
            'admin': '/admin/',
        },
    })


def dist_asset_view(request, path=''):
    """Serve Vite dist assets when serving the built frontend directly through Django."""
    if not FRONTEND_DIST_DIR.is_dir():
        raise Http404('Static build not found')
    return serve(request, path, document_root=FRONTEND_DIST_DIR)


urlpatterns = [
    path('', root_view, name='root'),
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
    re_path(r'^(?P<path>(?:assets|images)/.*|favicon\.svg|icons\.svg)$', dist_asset_view),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
