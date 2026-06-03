/**
 * Memory card component — inline card showing saved/updated/rejected memory.
 *
 * Types:
 * - new: "AI just remembered this"
 * - source: "AI used this memory to answer"
 * - rejected: "AI refused to save this (sensitive content)"
 */
Component({
  properties: {
    cardType: { type: String, value: 'new' },  // 'new' | 'source' | 'rejected'
    memory: { type: Object, value: {} }
  },

  methods: {
    onTap() {
      // TODO: Navigate to memory detail or expand/collapse
    },

    onLongPress() {
      // TODO: Show correction UI for 'new' cards (Phase 2)
    }
  }
});
