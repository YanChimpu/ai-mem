/**
 * Memory detail page — view a single memory with full Markdown content.
 */
Page({
  data: {
    type: '',
    slug: '',
    title: '',
    content: '',
    frontmatter: {},
    updated: ''
  },

  onLoad(options) {
    // TODO: Load memory detail from API based on options.type and options.slug
  }
});
