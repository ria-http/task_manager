from django.contrib import admin
from django.urls import include, path

from tasks.views import HomeView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('users/', include('users.urls')),
    path('tasks/', include('tasks.urls')),
    path('', HomeView.as_view(), name='home'),
]
