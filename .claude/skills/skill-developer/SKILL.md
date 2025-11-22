---
name: skill-developer
description: Create and manage Claude Code skills following best practices. Use when creating new skills, modifying skill-rules.json, understanding trigger patterns, working with hooks, debugging skill activation, or implementing skills. Covers skill structure, YAML frontmatter, trigger types (keywords, intent patterns, file paths, content patterns), enforcement levels (block, suggest, warn), and the 500-line rule.
---

# Skill Developer Guide

## Purpose

Comprehensive guide for creating and managing skills in Claude Code with auto-activation system, following Anthropic's official best practices including the 500-line rule and progressive disclosure pattern.

## When to Use This Skill

Automatically activates when you mention:
- Creating or adding skills
- Modifying skill triggers or rules
- Understanding how skill activation works
- Debugging skill activation issues
- Working with skill-rules.json
- Hook system mechanics
- Claude Code best practices

---

## System Overview

### Hook Architecture

**UserPromptSubmit Hook** (Proactive Suggestions)
- **File**: `.claude/hooks/skill-activation-prompt.ts`
- **Trigger**: BEFORE Claude sees user's prompt
- **Purpose**: Suggest relevant skills based on keywords + intent patterns
- **Method**: Injects formatted reminder as context (stdout → Claude's input)
- **Use Cases**: Topic-based skills, implicit work detection

### Configuration File

**Location**: `.claude/skills/skill-rules.json`

Defines:
- All skills and their trigger conditions
- Enforcement levels (block, suggest, warn)
- File path patterns (glob)
- Content detection patterns (regex)
- Skip conditions (session tracking, file markers, env vars)

---

## Skill Types

### 1. Guardrail Skills

**Purpose:** Enforce critical best practices that prevent errors

**Characteristics:**
- Type: `"guardrail"`
- Enforcement: `"block"` or `"suggest"`
- Priority: `"critical"` or `"high"`
- Prevent common mistakes
- Session-aware (don't repeat in same session)

**Example:**
```json
{
    "html-template-guidelines": {
        "type": "guardrail",
        "enforcement": "suggest",
        "priority": "high",
        "description": "HTML template best practices"
    }
}
```

**When to Use:**
- Mistakes that cause runtime errors
- Data integrity concerns
- Critical compatibility issues
- Security vulnerabilities

### 2. Domain Skills

**Purpose:** Provide comprehensive guidance for specific areas

**Characteristics:**
- Type: `"domain"`
- Enforcement: `"suggest"`
- Priority: `"high"` or `"medium"`
- Advisory, not mandatory
- Topic or domain-specific
- Comprehensive documentation

**Examples:**
- `python-backend-guidelines` - Flask/Python patterns
- `api-testing` - pytest testing patterns

**When to Use:**
- Complex systems requiring deep knowledge
- Best practices documentation
- Architectural patterns
- How-to guides

---

## Quick Start: Creating a New Skill

### Step 1: Create Skill File

**Location:** `.claude/skills/{skill-name}/SKILL.md`

**Template:**
```markdown
---
name: my-new-skill
description: Brief description including keywords that trigger this skill. Mention topics, file types, and use cases. Be explicit about trigger terms.
---

# My New Skill

## Purpose
What this skill helps with

## When to Use
Specific scenarios and conditions

## Key Information
The actual guidance, documentation, patterns, examples
```

**Best Practices:**
- ✅ **Name**: Lowercase, hyphens, gerund form (verb + -ing) preferred
- ✅ **Description**: Include ALL trigger keywords/phrases (max 1024 chars)
- ✅ **Content**: Under 500 lines - use reference files for details
- ✅ **Examples**: Real code examples
- ✅ **Structure**: Clear headings, lists, code blocks

### Step 2: Add to skill-rules.json

**Basic Template:**
```json
{
    "skills": {
        "my-new-skill": {
            "type": "domain",
            "enforcement": "suggest",
            "priority": "medium",
            "description": "Brief skill description",
            "promptTriggers": {
                "keywords": ["keyword1", "keyword2"],
                "intentPatterns": [
                    "(create|add).*?something",
                    "(how to|how do).*?task"
                ]
            },
            "fileTriggers": {
                "pathPatterns": [
                    "api/**/*.py",
                    "**/test_*.py"
                ],
                "contentPatterns": [
                    "@app\\.route",
                    "def test_"
                ]
            }
        }
    }
}
```

### Step 3: Test Triggers

**Test UserPromptSubmit:**
```bash
cd .claude/hooks
echo '{"session_id":"test","prompt":"your test prompt"}' | \
  npx tsx skill-activation-prompt.ts
```

### Step 4: Follow Best Practices

✅ Keep SKILL.md under 500 lines
✅ Use progressive disclosure with reference files
✅ Write detailed description with trigger keywords
✅ Test with 3+ real scenarios before documenting
✅ Iterate based on actual usage

---

## Trigger Types

### 1. Keyword Triggers

Match explicit terms in user prompts.

**Example:**
```json
"keywords": [
    "backend",
    "flask",
    "api endpoint",
    "route",
    "database",
    "supabase"
]
```

**Best Practices:**
- Include variations (singular/plural)
- Add common synonyms
- Use lowercase
- Include domain-specific terms

### 2. Intent Pattern Triggers

Use regex to detect user intent.

**Example:**
```json
"intentPatterns": [
    "(create|add|implement|build).*?(route|endpoint|API)",
    "(test|debug|verify).*?(route|endpoint)",
    "(how to|best practice).*?(flask|backend)"
]
```

**Common Patterns:**
```json
// Action + Object
"(create|add|build|make).*?(component|feature)"

// Debugging
"(fix|debug|solve|resolve).*?(error|bug|issue)"

// Questions
"(how do|how to|how does|what is).*?topic"

// Best practices
"(best practice|recommended|should I).*?topic"
```

### 3. File Path Triggers

Activate based on file location.

**Example:**
```json
"pathPatterns": [
    "api/**/*.py",              // All Python in api/
    "**/test_*.py",            // All test files
    "api/templates/**/*.html"   // All HTML templates
]
```

**Exclusions:**
```json
"pathExclusions": [
    "**/__pycache__/**",
    "**/node_modules/**",
    "**/*.pyc"
]
```

### 4. Content Pattern Triggers

Activate based on file contents.

**Example:**
```json
"contentPatterns": [
    "@app\\.route",              // Flask routes
    "from flask import",         // Flask imports
    "supabase\\.",              // Supabase calls
    "def test_"                 // Test functions
]
```

**Note:** Use double backslash for regex escaping in JSON.

---

## Enforcement Levels

### BLOCK (Critical Guardrails)

- Physically prevents Edit/Write tool execution
- Claude sees message and must use skill to proceed
- **Use For**: Critical mistakes, data integrity, security issues

**Example:**
```json
{
    "type": "guardrail",
    "enforcement": "block",
    "priority": "critical",
    "blockMessage": "⚠️ BLOCKED - Action Required\n\nUse the 'skill-name' skill before proceeding."
}
```

### SUGGEST (Recommended)

- Reminder injected before Claude sees prompt
- Claude is aware of relevant skills
- Not enforced, just advisory
- **Use For**: Domain guidance, best practices

**Example:**
```json
{
    "type": "domain",
    "enforcement": "suggest",
    "priority": "high"
}
```

### WARN (Optional)

- Low priority suggestions
- Advisory only, minimal enforcement
- **Use For**: Nice-to-have suggestions

---

## Skill Structure Best Practices

### SKILL.md Template

```markdown
---
name: skill-name
description: Comprehensive description with all trigger keywords
---

# Skill Name

## Purpose
Clear statement of what this skill provides

## When to Use This Skill
Specific scenarios when skill should activate

---

## Core Principles
3-5 fundamental principles with examples

### 1. Principle Name
Explanation with code examples

---

## Main Content
Organized sections with:
- Clear headings
- Code examples
- DO/DON'T comparisons
- Practical patterns

---

## Common Patterns
Reusable code snippets

---

## Quick Reference
- Tables
- Checklists
- Common commands
- Anti-patterns to avoid

---

**Skill Status**: COMPLETE ✅
**Lines**: < 500
```

### File Organization

```
.claude/skills/
├── skill-rules.json              # Master configuration
├── settings.json                 # Hook registration
├── skill-name/
│   ├── SKILL.md                 # Main skill (< 500 lines)
│   └── resources/               # Optional resources
│       ├── advanced.md          # Advanced topics
│       ├── examples.md          # Extended examples
│       └── reference.md         # API reference
```

---

## Testing Checklist

When creating a new skill, verify:

- [ ] Skill file created in `.claude/skills/{name}/SKILL.md`
- [ ] Proper frontmatter with name and description
- [ ] Entry added to `skill-rules.json`
- [ ] Keywords tested with real prompts
- [ ] Intent patterns tested with variations
- [ ] File path patterns tested with actual files
- [ ] Content patterns tested against file contents
- [ ] Priority level matches importance
- [ ] No false positives in testing
- [ ] No false negatives in testing
- [ ] JSON syntax validated: `cat skill-rules.json | jq .`
- [ ] **SKILL.md under 500 lines** ⭐

---

## Common Patterns Library

### Intent Patterns

```json
// Creating/Adding
"(create|add|implement|build|make|generate).*?(feature|component|function)"

// Modifying
"(update|modify|change|edit|refactor).*?(code|file|function)"

// Testing
"(test|verify|validate|check).*?(endpoint|route|function)"

// Debugging
"(fix|debug|solve|resolve|troubleshoot).*?(error|bug|issue|problem)"

// Questions
"(how do|how to|how does|what is|explain).*?topic"

// Best Practices
"(best practice|recommended|should I|correct way).*?topic"
```

### File Path Patterns

```json
// Python
"**/*.py"                    // All Python files
"api/**/*.py"               // Python in api/
"**/test_*.py"              // Test files

// Templates
"api/templates/**/*.html"    // HTML templates
"**/templates/**/*.html"    // Any templates

// Tests
"tests/**/*.py"             // Test directory
"**/*_test.py"              // Test files
```

### Content Patterns

```json
// Python/Flask
"from flask import"
"@app\\.route"
"@router\\."
"def .*\\(.*request.*\\):"

// Testing
"def test_"
"import pytest"
"@pytest\\.fixture"

// Database
"supabase\\."
"SELECT .*FROM"
"\\.execute\\(\\)"
```

---

## Troubleshooting

### Skill Not Triggering

**Check:**
1. Keywords match user prompt
2. Intent patterns are correct regex
3. File paths match project structure
4. JSON syntax is valid

**Test manually:**
```bash
cd .claude/hooks
echo '{"prompt":"test creating api"}' | npx tsx skill-activation-prompt.ts
```

### False Positives (Too Many Triggers)

**Solutions:**
- Make keywords more specific
- Refine intent patterns
- Add exclusion patterns
- Lower priority level

### JSON Validation Errors

**Validate:**
```bash
cat .claude/skills/skill-rules.json | jq .
```

**Common errors:**
- Missing commas
- Trailing commas
- Unescaped backslashes in regex
- Unclosed brackets

---

## Current Project Skills

This project includes:

1. **python-backend-guidelines** - Flask/Python backend patterns
2. **html-template-guidelines** - Jinja2 template best practices
3. **api-testing** - pytest testing patterns
4. **skill-developer** - Meta-skill for managing skills

### Adapting Skills

To customize for your project:

1. **Update path patterns** in `skill-rules.json`
   ```json
   "pathPatterns": [
       "your_api_folder/**/*.py",  // Change to your structure
       "your_templates/**/*.html"
   ]
   ```

2. **Add project-specific keywords**
   ```json
   "keywords": [
       "your_framework",
       "your_database",
       "project_specific_term"
   ]
   ```

3. **Adjust priority levels** based on importance

---

## Quick Reference

### Create New Skill (4 Steps)

1. Create `.claude/skills/{name}/SKILL.md` with frontmatter
2. Add entry to `.claude/skills/skill-rules.json`
3. Test with `npx tsx` commands
4. Keep SKILL.md under 500 lines

### Trigger Types

- **Keywords**: Explicit topic mentions
- **Intent**: Implicit action detection (regex)
- **File Paths**: Location-based activation (glob)
- **Content**: Technology-specific detection (regex)

### Enforcement

- **BLOCK**: Exit code 2, critical only
- **SUGGEST**: Inject context, most common
- **WARN**: Advisory, rarely used

### Best Practices

✅ **500-line rule**: Keep SKILL.md under 500 lines
✅ **Progressive disclosure**: Use reference files for details
✅ **Rich descriptions**: Include all trigger keywords (max 1024 chars)
✅ **Test first**: Build 3+ evaluations before extensive documentation
✅ **Gerund naming**: Prefer verb + -ing (e.g., "testing-apis")

---

## Related Files

**Configuration:**
- `.claude/skills/skill-rules.json` - Master configuration
- `.claude/hooks/state/` - Session tracking
- `.claude/skills/settings.json` - Hook registration

**Hooks:**
- `.claude/hooks/skill-activation-prompt.ts` - UserPromptSubmit
- `.claude/hooks/skill-activation-prompt.sh` - Shell wrapper

**All Skills:**
- `.claude/skills/*/SKILL.md` - Skill content files

---

**Skill Status**: COMPLETE ✅
**Line Count**: < 500 ✅
**Progressive Disclosure**: Reference files for detailed information ✅

**Next Steps**: Create more skills as needed, refine patterns based on usage
