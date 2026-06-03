/**
 * AI Memo Mini Program — App entry
 *
 * Initializes the app, handles login, and manages global state.
 */

App({
  globalData: {
    token: null,
    openid: null,
    isLoggedIn: false,
    baseURL: 'https://your-domain.com/api'
  },

  onLaunch() {
    // TODO: Check login status, initialize API client
  }
});
