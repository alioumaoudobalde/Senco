/**
 * Card Component
 * Reusable card container for content
 */
class Card {
  constructor(options = {}) {
    this.title = options.title || '';
    this.content = options.content || '';
    this.footer = options.footer || '';
    this.className = options.className || '';
  }

  render() {
    return `
      <div class="card ${this.className}">
        ${this.title ? `
          <div class="card-header">
            <h3 class="card-title">${this.title}</h3>
          </div>
        ` : ''}
        ${this.content ? `
          <div class="card-content">
            ${this.content}
          </div>
        ` : ''}
        ${this.footer ? `
          <div class="card-footer">
            ${this.footer}
          </div>
        ` : ''}
      </div>
    `;
  }

  mount(selector) {
    const container = document.querySelector(selector);
    if (container) {
      container.innerHTML = this.render();
    }
    return container;
  }
}

export default Card;
