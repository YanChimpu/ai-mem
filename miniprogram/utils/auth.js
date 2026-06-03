/**
 * WeChat login flow.
 *
 * wx.login() → get code → exchange for token → store token.
 */

const { request } = require('./api');

async function login() {
  return new Promise((resolve, reject) => {
    wx.login({
      success(res) {
        if (res.code) {
          // TODO: Send code to backend, receive token, store it
          // request('POST', '/api/auth/login', { code: res.code })
          resolve(res.code);
        } else {
          reject(new Error('wx.login failed: ' + res.errMsg));
        }
      },
      fail(err) {
        reject(err);
      }
    });
  });
}

function getToken() {
  return wx.getStorageSync('token');
}

function isLoggedIn() {
  return !!wx.getStorageSync('token');
}

function logout() {
  wx.removeStorageSync('token');
  getApp().globalData.isLoggedIn = false;
}

module.exports = {
  login,
  getToken,
  isLoggedIn,
  logout
};
