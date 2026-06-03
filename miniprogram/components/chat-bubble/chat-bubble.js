/**
 * Chat bubble component — renders a single AI or user message.
 */
Component({
  properties: {
    message: { type: Object, value: {} },
    role: { type: String, value: 'user' }  // 'user' | 'assistant'
  },

  methods: {
    onLongPress() {
      // TODO: Copy text or show correction UI
    }
  }
});
