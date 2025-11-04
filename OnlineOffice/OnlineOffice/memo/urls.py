from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("register/", views.register, name="register"),
    path("memo/<int:memo_id>/", views.memo_detail, name="memo_detail"),
    path("memo/<int:memo_id>/edit/", views.edit_memo, name="edit_memo"),
    path("memo/<int:memo_id>/delete/", views.delete_memo, name="delete_memo"),
    path("add/", views.add_memo, name="add_memo"),
    path("user/<int:user_id>/", views.user_profile, name="user_profile"),  # Add this line
]
