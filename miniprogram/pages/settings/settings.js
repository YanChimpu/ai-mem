/**
 * Settings page.
 */
const { clearAllData } = require('../../utils/storage');

Page({
  data: {
    wikiStats: { total: 0, byType: {} }
  },

  onLoad() {
    // TODO: Load wiki stats
  },

  onClearData() {
    // TODO: Confirm dialog, clear local storage + API call
  }
});
