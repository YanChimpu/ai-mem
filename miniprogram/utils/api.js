/**
 * API client — wraps wx.request for backend communication.
 *
 * Handles auth token injection, error responses, and retry logic.
 */

const { login } = require('./auth');

function request(method, path, data = {}) {
  return new Promise((resolve, reject) => {
    const token = wx.getStorageSync('token');
    const baseURL = getApp().globalData.baseURL;

    wx.request({
      url: `${baseURL}${path}`,
      method,
      data,
      header: {
        'Content-Type': 'application/json',
        'Authorization': token ? `Bearer ${token}` : ''
      },
      timeout: 55000,
      success(res) {
        if (res.statusCode === 200) {
          resolve(res.data);
        } else if (res.statusCode === 401) {
          login().then(() => request(method, path, data).then(resolve).catch(reject));
        } else {
          reject(res.data);
        }
      },
      fail(err) {
        reject(err);
      }
    });
  });
}

async function sendMessage(message, sessionId) {
  return await request('POST', '/api/chat', { message, session_id: sessionId });
}

async function getMemories(type, query, page) {
  const params = {};
  if (type) params.type = type;
  if (query) params.q = query;
  if (page) params.page = page;
  const queryStr = Object.keys(params).map(k => `${k}=${encodeURIComponent(params[k])}`).join('&');
  return await request('GET', `/api/memories?${queryStr}`);
}

async function getMemoryDetail(type, slug) {
  return await request('GET', `/api/memories/${type}/${slug}`);
}

module.exports = {
  request,
  sendMessage,
  getMemories,
  getMemoryDetail
};
