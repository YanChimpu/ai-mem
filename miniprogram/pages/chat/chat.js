/**
 * Chat page — main conversation interface.
 *
 * Handles message send/receive, loading states, and memory card display.
 */

const { sendMessage } = require('../../utils/api');

Page({
  data: {
    messages: [],
    inputValue: '',
    isLoading: false,
    sessionId: null,
  },

  onLoad() {
    // TODO: Initialize or resume session
  },

  onInput(e) {
    this.setData({ inputValue: e.detail.value });
  },

  async onSend() {
    // TODO: Send message, show loading, handle response + memory_updates
  },

  scrollToBottom() {
    // TODO: Auto-scroll to latest message
  }
});
