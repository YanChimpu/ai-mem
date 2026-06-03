/**
 * Local storage helpers.
 *
 * Chat history cache, settings, etc. stored via wx.setStorageSync.
 */

const CACHE_KEYS = {
  CHAT_HISTORY: 'chat_history',
  RECENT_SESSION: 'recent_session',
  SETTINGS: 'settings'
};

function getChatHistory(sessionId) {
  return wx.getStorageSync(`${CACHE_KEYS.CHAT_HISTORY}_${sessionId}`) || [];
}

function saveChatHistory(sessionId, messages) {
  wx.setStorageSync(`${CACHE_KEYS.CHAT_HISTORY}_${sessionId}`, messages);
}

function getRecentSessionId() {
  return wx.getStorageSync(CACHE_KEYS.RECENT_SESSION) || null;
}

function saveRecentSessionId(sessionId) {
  wx.setStorageSync(CACHE_KEYS.RECENT_SESSION, sessionId);
}

function clearAllData() {
  wx.clearStorageSync();
}

module.exports = {
  CACHE_KEYS,
  getChatHistory,
  saveChatHistory,
  getRecentSessionId,
  saveRecentSessionId,
  clearAllData
};
