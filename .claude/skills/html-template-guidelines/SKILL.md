---
name: html-template-guidelines
description: HTML template best practices for Flask/Jinja2 applications. Use when creating or modifying HTML templates, working with Jinja2 syntax, styling pages, building forms, handling user input, creating responsive layouts, or organizing frontend code with embedded CSS and JavaScript.
---

# HTML Template Guidelines

## Purpose

Best practices for creating maintainable HTML templates in Flask applications using Jinja2 templating engine. Covers structure, styling, forms, JavaScript integration, and accessibility.

## When to Use This Skill

Automatically activates when you:
- Create or modify HTML templates
- Work with Jinja2 template syntax
- Build forms or user interfaces
- Add CSS styling or JavaScript
- Implement responsive designs
- Handle user interactions

---

## Core Principles

### 1. **Semantic HTML**

Use proper HTML5 semantic elements for better accessibility and SEO.

**DO:**
```html
<header>
    <h1>Page Title</h1>
    <nav>
        <ul>
            <li><a href="/">Home</a></li>
        </ul>
    </nav>
</header>

<main>
    <article>
        <h2>Article Title</h2>
        <p>Content...</p>
    </article>
</main>

<footer>
    <p>&copy; 2024 Company Name</p>
</footer>
```

**DON'T:**
```html
<div class="header">
    <div class="title">Page Title</div>
    <div class="navigation">...</div>
</div>
```

### 2. **Accessibility First**

Make your templates accessible to all users.

**Key Requirements:**
- Proper heading hierarchy (h1 → h2 → h3)
- Alt text for images
- Labels for form inputs
- ARIA attributes where needed
- Sufficient color contrast
- Keyboard navigation support

**Example:**
```html
<!-- Good form accessibility -->
<form>
    <label for="username">Username:</label>
    <input
        type="text"
        id="username"
        name="username"
        aria-describedby="username-help"
        required
    >
    <small id="username-help">Enter your group username</small>
</form>

<!-- Good button accessibility -->
<button
    type="submit"
    aria-label="Submit group work"
    class="btn-primary"
>
    Submit
</button>
```

### 3. **Responsive Design**

Ensure templates work on all screen sizes.

```css
/* Mobile-first approach */
.container {
    max-width: 100%;
    padding: 20px;
}

/* Tablet */
@media (min-width: 768px) {
    .container {
        max-width: 750px;
        margin: 0 auto;
    }
}

/* Desktop */
@media (min-width: 1200px) {
    .container {
        max-width: 1200px;
    }
}
```

---

## Jinja2 Template Syntax

### Variable Output

```html
<!-- Simple variable -->
<h1>{{ group_name }}</h1>

<!-- With filter -->
<p>{{ description|safe }}</p>
<p>Created: {{ created_at|datetimeformat }}</p>

<!-- With default -->
<p>{{ project_name|default('No Project') }}</p>
```

### Control Structures

**Conditionals:**
```html
{% if user_logged_in %}
    <p>Welcome, {{ username }}!</p>
    <a href="/logout">Logout</a>
{% else %}
    <a href="/login">Login</a>
{% endif %}

<!-- Complex conditions -->
{% if group.stage_status == 'completed' %}
    <span class="badge-success">Completed</span>
{% elif group.stage_status == 'in_progress' %}
    <span class="badge-warning">In Progress</span>
{% else %}
    <span class="badge-default">Not Started</span>
{% endif %}
```

**Loops:**
```html
{% for document in documents %}
    <div class="document-card">
        <h3>{{ document.title }}</h3>
        <p>{{ document.description }}</p>
        <a href="{{ document.url }}">Download</a>
    </div>
{% else %}
    <p>No documents available.</p>
{% endfor %}

<!-- With loop variables -->
{% for item in items %}
    <div class="{{ 'odd' if loop.index is odd else 'even' }}">
        {{ loop.index }}. {{ item.name }}
    </div>
{% endfor %}
```

### Template Inheritance

**Base template (base.html):**
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Default Title{% endblock %}</title>
    <style>
        {% block styles %}
        /* Base styles */
        {% endblock %}
    </style>
</head>
<body>
    <header>
        {% block header %}
        <h1>Site Header</h1>
        {% endblock %}
    </header>

    <main>
        {% block content %}
        <!-- Page content goes here -->
        {% endblock %}
    </main>

    <footer>
        {% block footer %}
        <p>&copy; 2024</p>
        {% endblock %}
    </footer>

    {% block scripts %}
    <!-- JavaScript -->
    {% endblock %}
</body>
</html>
```

**Child template:**
```html
{% extends "base.html" %}

{% block title %}Group Portal{% endblock %}

{% block styles %}
    {{ super() }}  <!-- Include parent styles -->
    <style>
        /* Additional styles */
    </style>
{% endblock %}

{% block content %}
    <h2>Welcome to Group Portal</h2>
    <!-- Page-specific content -->
{% endblock %}
```

### Macros (Reusable Components)

```html
<!-- Define macro -->
{% macro render_button(text, type='button', class='btn') %}
    <button type="{{ type }}" class="{{ class }}">
        {{ text }}
    </button>
{% endmacro %}

{% macro render_card(title, content) %}
    <div class="card">
        <h3>{{ title }}</h3>
        <p>{{ content }}</p>
    </div>
{% endmacro %}

<!-- Use macro -->
{{ render_button('Submit', type='submit', class='btn-primary') }}
{{ render_card('Stage 1', 'Complete the initial setup') }}
```

---

## Forms

### Best Practices

**Complete form example:**
```html
<form action="/api/submit" method="POST" enctype="multipart/form-data">
    <!-- CSRF Protection (if using Flask-WTF) -->
    {{ csrf_token() }}

    <!-- Text input -->
    <div class="form-group">
        <label for="group_name">Group Name <span class="required">*</span></label>
        <input
            type="text"
            id="group_name"
            name="group_name"
            required
            maxlength="100"
            placeholder="Enter your group name"
            aria-describedby="group-name-help"
        >
        <small id="group-name-help">Choose a unique name for your group</small>
    </div>

    <!-- Textarea -->
    <div class="form-group">
        <label for="description">Description</label>
        <textarea
            id="description"
            name="description"
            rows="4"
            maxlength="500"
        ></textarea>
    </div>

    <!-- Select -->
    <div class="form-group">
        <label for="stage">Project Stage</label>
        <select id="stage" name="stage" required>
            <option value="">Select a stage</option>
            {% for stage in stages %}
                <option value="{{ stage.id }}">{{ stage.name }}</option>
            {% endfor %}
        </select>
    </div>

    <!-- File upload -->
    <div class="form-group">
        <label for="document">Upload Document</label>
        <input
            type="file"
            id="document"
            name="document"
            accept=".pdf,.docx,.txt"
        >
    </div>

    <!-- Checkbox -->
    <div class="form-group">
        <label>
            <input type="checkbox" name="agree" required>
            I agree to the terms and conditions
        </label>
    </div>

    <!-- Submit buttons -->
    <div class="form-actions">
        <button type="submit" class="btn-primary">Submit</button>
        <button type="button" class="btn-secondary" onclick="history.back()">
            Cancel
        </button>
    </div>
</form>
```

### Form Validation

**Client-side validation:**
```html
<form onsubmit="return validateForm()">
    <input type="email" id="email" required>
    <input type="password" id="password" minlength="8" required>
</form>

<script>
function validateForm() {
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;

    if (!email.includes('@')) {
        alert('Please enter a valid email');
        return false;
    }

    if (password.length < 8) {
        alert('Password must be at least 8 characters');
        return false;
    }

    return true;
}
</script>
```

### Error Display

```html
{% if error %}
    <div class="alert alert-danger" role="alert">
        <strong>Error:</strong> {{ error }}
    </div>
{% endif %}

{% if success %}
    <div class="alert alert-success" role="alert">
        <strong>Success:</strong> {{ success }}
    </div>
{% endif %}
```

---

## CSS Organization

### Inline Styles Structure

For standalone templates, organize CSS in this order:

```html
<style>
    /* 1. Reset/Base Styles */
    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }

    body {
        font-family: 'Segoe UI', sans-serif;
        line-height: 1.6;
        color: #333;
    }

    /* 2. Layout Components */
    .container {
        max-width: 1200px;
        margin: 0 auto;
        padding: 20px;
    }

    .header {
        background: #1B5E4F;
        padding: 40px;
    }

    /* 3. Common Elements */
    .btn {
        padding: 10px 20px;
        border: none;
        border-radius: 5px;
        cursor: pointer;
    }

    /* 4. Specific Components */
    .document-card {
        background: white;
        padding: 20px;
        border-radius: 8px;
    }

    /* 5. States and Modifiers */
    .btn:hover {
        opacity: 0.9;
    }

    .is-active {
        background-color: #D4AF37;
    }

    /* 6. Responsive Design */
    @media (max-width: 768px) {
        .container {
            padding: 10px;
        }
    }
</style>
```

### CSS Best Practices

**DO:**
- Use meaningful class names (`btn-primary` not `btn1`)
- Follow BEM naming convention for complex components
- Use CSS variables for colors and repeated values
- Add transitions for smooth interactions

**Example with CSS variables:**
```css
:root {
    --color-primary: #1B5E4F;
    --color-secondary: #7A1E3F;
    --color-accent: #D4AF37;
    --spacing-unit: 20px;
    --border-radius: 8px;
}

.card {
    background: white;
    padding: var(--spacing-unit);
    border-radius: var(--border-radius);
    border-left: 4px solid var(--color-primary);
}
```

---

## JavaScript Integration

### Event Handling

```html
<script>
    // Wait for DOM to load
    document.addEventListener('DOMContentLoaded', function() {
        // Initialize components
        initializeForms();
        setupEventListeners();
    });

    function setupEventListeners() {
        const submitBtn = document.getElementById('submit-btn');
        submitBtn.addEventListener('click', handleSubmit);

        const fileInput = document.getElementById('file-input');
        fileInput.addEventListener('change', handleFileSelect);
    }

    function handleSubmit(event) {
        event.preventDefault();
        // Handle form submission
    }
</script>
```

### AJAX Requests

```html
<script>
    async function submitForm(formData) {
        try {
            const response = await fetch('/api/submit', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(formData)
            });

            if (!response.ok) {
                throw new Error('Submission failed');
            }

            const result = await response.json();
            showSuccess('Submission successful!');
            return result;

        } catch (error) {
            console.error('Error:', error);
            showError('Failed to submit. Please try again.');
        }
    }

    function showSuccess(message) {
        const alert = document.createElement('div');
        alert.className = 'alert alert-success';
        alert.textContent = message;
        document.body.insertBefore(alert, document.body.firstChild);
    }
</script>
```

### Form Submission with Validation

```html
<script>
    document.getElementById('myForm').addEventListener('submit', async function(e) {
        e.preventDefault();

        // Validate
        if (!validateForm()) {
            return;
        }

        // Get form data
        const formData = new FormData(this);
        const data = Object.fromEntries(formData.entries());

        // Submit
        try {
            const response = await fetch('/api/groups', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            });

            if (response.ok) {
                window.location.href = '/success';
            } else {
                const error = await response.json();
                alert('Error: ' + error.message);
            }
        } catch (err) {
            console.error('Submission error:', err);
            alert('Network error. Please try again.');
        }
    });
</script>
```

---

## Common Patterns

### Loading States

```html
<button id="submit-btn" onclick="submitWithLoading()">
    <span class="btn-text">Submit</span>
    <span class="loading-spinner" style="display:none;">⏳</span>
</button>

<script>
    async function submitWithLoading() {
        const btn = document.getElementById('submit-btn');
        const text = btn.querySelector('.btn-text');
        const spinner = btn.querySelector('.loading-spinner');

        // Show loading
        btn.disabled = true;
        text.style.display = 'none';
        spinner.style.display = 'inline';

        try {
            await submitData();
        } finally {
            // Hide loading
            btn.disabled = false;
            text.style.display = 'inline';
            spinner.style.display = 'none';
        }
    }
</script>
```

### Modal Dialogs

```html
<div id="modal" class="modal" style="display:none;">
    <div class="modal-content">
        <span class="close" onclick="closeModal()">&times;</span>
        <h2>Modal Title</h2>
        <p>Modal content...</p>
    </div>
</div>

<style>
    .modal {
        display: none;
        position: fixed;
        z-index: 1000;
        left: 0;
        top: 0;
        width: 100%;
        height: 100%;
        background-color: rgba(0,0,0,0.5);
    }

    .modal-content {
        background-color: white;
        margin: 15% auto;
        padding: 20px;
        border-radius: 8px;
        width: 80%;
        max-width: 500px;
    }
</style>

<script>
    function openModal() {
        document.getElementById('modal').style.display = 'block';
    }

    function closeModal() {
        document.getElementById('modal').style.display = 'none';
    }

    // Close on outside click
    window.onclick = function(event) {
        const modal = document.getElementById('modal');
        if (event.target === modal) {
            closeModal();
        }
    }
</script>
```

### Dynamic Content Updates

```html
<div id="content-area"></div>

<script>
    async function loadContent() {
        const response = await fetch('/api/data');
        const data = await response.json();

        const html = data.items.map(item => `
            <div class="item">
                <h3>${escapeHtml(item.title)}</h3>
                <p>${escapeHtml(item.description)}</p>
            </div>
        `).join('');

        document.getElementById('content-area').innerHTML = html;
    }

    // Security: Escape HTML to prevent XSS
    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
</script>
```

---

## Security Considerations

### XSS Prevention

**In Jinja2:**
```html
<!-- Automatic escaping (default) -->
<p>{{ user_input }}</p>

<!-- Manual safe (use carefully!) -->
<p>{{ trusted_html|safe }}</p>

<!-- Force escape -->
<p>{{ potentially_unsafe|e }}</p>
```

**In JavaScript:**
```javascript
// Never use innerHTML with user input
// BAD:
element.innerHTML = userInput;

// GOOD:
element.textContent = userInput;
// or
element.innerHTML = escapeHtml(userInput);
```

### CSRF Protection

```html
<!-- Include CSRF token in forms -->
<form method="POST">
    <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">
    <!-- form fields -->
</form>

<!-- Include in AJAX requests -->
<script>
    fetch('/api/endpoint', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': '{{ csrf_token() }}'
        },
        body: JSON.stringify(data)
    });
</script>
```

---

## Performance Tips

1. **Minimize inline styles** - Consider external CSS for larger projects
2. **Defer JavaScript** - Load non-critical JS at the end
3. **Optimize images** - Use appropriate formats and sizes
4. **Use CSS animations** - Instead of JavaScript for simple effects
5. **Minimize DOM manipulation** - Batch updates when possible

---

## Quick Reference

### Common Jinja2 Filters

| Filter | Purpose | Example |
|--------|---------|---------|
| `safe` | Mark string as safe HTML | `{{ html\|safe }}` |
| `length` | Get length | `{{ items\|length }}` |
| `default` | Default value | `{{ var\|default('N/A') }}` |
| `title` | Title case | `{{ name\|title }}` |
| `upper/lower` | Change case | `{{ text\|upper }}` |
| `trim` | Remove whitespace | `{{ text\|trim }}` |

### Anti-Patterns to Avoid

❌ Inline event handlers (use addEventListener)
❌ Global variables in JavaScript
❌ Missing alt attributes on images
❌ Non-semantic div soup
❌ Hardcoded colors (use CSS variables)
❌ Missing form labels
❌ Not escaping user input
❌ Inaccessible interactive elements

---

**Skill Status**: COMPLETE ✅
**Project Type**: Flask + Jinja2 Templates
**Lines**: < 500
