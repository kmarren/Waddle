from django.test import SimpleTestCase
from django.urls import reverse, resolve
from users import views as user_views
from django.contrib.auth import views as auth_views
from mapapp import views as mapapp_views


class TestWaddleUrlPatternsResolve(SimpleTestCase):
    """
    Verify that any urlpattern with a specified view in `waddle`
    resolves to the appropriate and corresponding view.
    """
    def test_register_url(self):
        url = reverse('register') # URL is: '/register/'
        resolved_view = resolve(url).func
        urlconf_view = user_views.register
        self.assertEqual(resolved_view, urlconf_view)

    def test_login_url(self):
        url = reverse('login') # URL is: '/login/'
        resolved_view = resolve(url).func.view_class
        urlconf_view = auth_views.LoginView
        self.assertEqual(resolved_view, urlconf_view)

    def test_logout_url(self):
        url = reverse('logout') # URL is: '/logout/'
        resolved_view = resolve(url).func.view_class
        urlconf_view = auth_views.LogoutView
        self.assertEqual(resolved_view, urlconf_view)


class TestMapappUrlPatternsResolve(SimpleTestCase):
    """
    Verify that any urlpattern with a specified view in `mapapp`
    resolves to the appropriate and corresponding view.
    """
    def test_map_url(self):
        url = reverse('map') # URL is: '/map/'
        resolved_view = resolve(url).func
        urlconf_view = mapapp_views.map_view
        self.assertEqual(resolved_view, urlconf_view)

    def test_events_json_url(self):
        url = reverse('events_json') # URL is: '/map/events-json/'
        resolved_view = resolve(url).func
        urlconf_view = mapapp_views.events_json
        self.assertEqual(resolved_view, urlconf_view)

    def test_event_delete_url(self):
        url = reverse('event_delete', args=['1']) # URL is: '/event/<int:pk>/delete/'
        resolved_view = resolve(url).func
        urlconf_view = mapapp_views.event_delete
        self.assertEqual(resolved_view, urlconf_view)

class TestUsersUrls(SimpleTestCase):
    """
    Verify that any urlpattern with a specified view in `users`
    resolves to the appropriate and corresponding view.

    functions are defined as:\n
    def test_`<path_name>`_url(self):
        url = reverse('`<path_name>`') #URL is: '`<route>`'
        resolved_view = resolve(url).func or resolve(url).func.view_class
        urlconf_view = view_func or ClassBasedView
        self.assertEqual(resolved_view, urlconf_view)
    """
    def test_landing_url(self):
        url = reverse('landing') # URL is: '/'
        resolved_view = resolve(url).func
        urlconf_view = user_views.landing_page
        self.assertEqual(resolved_view, urlconf_view)
    
    def test_account_modal_url(self):
        url = reverse('account_modal') # URL is: '/account/'
        resolved_view = resolve(url).func
        urlconf_view = user_views.account_modal
        self.assertEqual(resolved_view, urlconf_view)

    def test_update_interests_url(self):
        url = reverse('update_interests') # URL is: '/account/update-interests/'
        resolved_view = resolve(url).func
        urlconf_view = user_views.update_interests
        self.assertEqual(resolved_view, urlconf_view)

    def test_toggle_save_event_url(self):
        url = reverse('toggle_save_event') # URL is: '/account/toggle-save-event/'
        resolved_view = resolve(url).func
        urlconf_view = user_views.toggle_save_event
        self.assertEqual(resolved_view, urlconf_view)

    def test_delete_account_url(self):
        url = reverse('delete_account') # URL is: '/account/delete-account/'
        resolved_view = resolve(url).func
        urlconf_view = user_views.delete_account
        self.assertEqual(resolved_view, urlconf_view)

    def test_onboarding_modal_url(self):
        url = reverse('onboarding_modal') # URL is: '/onboarding/'
        resolved_view = resolve(url).func
        urlconf_view = user_views.onboarding_modal
        self.assertEqual(resolved_view, urlconf_view)

    def test_submit_onboarding_url(self):
        url = reverse('submit_onboarding') # URL is: '/account/submit/'
        resolved_view = resolve(url).func
        urlconf_view = user_views.submit_onboarding
        self.assertEqual(resolved_view, urlconf_view)
    
    def test_change_password_ajax_url(self):
        url = reverse('change_password_ajax') # URL is: '/account/change-password/'
        resolved_view = resolve(url).func
        urlconf_view = user_views.change_password_ajax
        self.assertEqual(resolved_view, urlconf_view)

    def test_password_change_done_url(self):
        url = reverse('password_change_done') # URL is: '/account/password_change/done/'
        resolved_view = resolve(url).func.view_class
        urlconf_view = auth_views.PasswordChangeDoneView
        self.assertEqual(resolved_view, urlconf_view)

    def test_check_username_url(self):
        url = reverse('check_username') # URL is: '/account/check-username/'
        resolved_view = resolve(url).func
        urlconf_view = user_views.check_username_availability
        self.assertEqual(resolved_view, urlconf_view)

    def test_check_email_url(self):
        url = reverse('check_email') # URL is: '/account/check-email/'
        resolved_view = resolve(url).func
        urlconf_view = user_views.check_email_availability
        self.assertEqual(resolved_view, urlconf_view)