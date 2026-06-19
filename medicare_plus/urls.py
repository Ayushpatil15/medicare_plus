"""Root URL configuration for MediCare+."""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('', include('accounts.urls')),
    path('doctors/', include('doctors.urls')),
    path('appointments/', include('appointments.urls')),
    path('prescriptions/', include('prescriptions.urls')),
    path('reviews/', include('reviews.urls')),
    path('adminpanel/', include('adminpanel.urls')),
    # REST API
    path('api/', include('doctors.api_urls')),
    path('api/', include('appointments.api_urls')),
    path('api/', include('prescriptions.api_urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
