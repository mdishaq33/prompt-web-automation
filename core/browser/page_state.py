"""DOM extraction and element indexing for the AI agent."""

INTERACTIVE_SELECTORS = (
    "a, button, input, select, textarea, [role='button'], "
    "[role='link'], [role='checkbox'], [role='radio'], [role='tab']"
)


async def extract_page_state(page):
    """Extract current page state: URL, title, interactive elements, visible text."""
    url = page.url
    title = await page.title()

    elements = await page.evaluate(f"""
    () => {{
        const els = document.querySelectorAll("{INTERACTIVE_SELECTORS}");
        const results = [];
        let idx = 0;
        for (const el of els) {{
            if (!el.offsetParent && el.tagName !== 'BODY' && el.tagName !== 'HTML') continue;
            const rect = el.getBoundingClientRect();
            if (rect.width === 0 && rect.height === 0) continue;

            const tag = el.tagName.toLowerCase();
            const role = el.getAttribute('role') || '';
            const text = (el.innerText || el.textContent || '').trim().substring(0, 80);
            const name = el.getAttribute('name') || '';
            const placeholder = el.getAttribute('placeholder') || '';
            const href = el.getAttribute('href') || '';
            const elType = el.getAttribute('type') || '';
            const value = el.value || '';
            const ariaLabel = el.getAttribute('aria-label') || '';
            const id_attr = el.getAttribute('id') || '';

            let options = [];
            if (tag === 'select') {{
                for (const opt of el.options) {{
                    options.push({{ value: opt.value, text: opt.text.trim() }});
                }}
            }}

            results.push({{
                idx: idx,
                tag: tag,
                role: role,
                type: elType,
                text: text,
                name: name,
                placeholder: placeholder,
                href: href,
                value: value,
                ariaLabel: ariaLabel,
                id_attr: id_attr,
                options: options
            }});
            idx++;
        }}
        return results;
    }}
    """)

    visible_text = await page.evaluate("""
    () => {
        const body = document.body;
        if (!body) return '';
        const text = body.innerText || body.textContent || '';
        return text.substring(0, 2000);
    }
    """)

    return {
        "url": url,
        "title": title,
        "elements": elements,
        "visible_text": visible_text.strip(),
    }


def format_state_for_llm(state):
    """Format page state into a compact text for the LLM."""
    lines = []
    lines.append(f"Page: {state['title']}")
    lines.append(f"URL: {state['url']}")
    lines.append("")
    lines.append("Interactive Elements:")

    for el in state["elements"]:
        idx = el["idx"]
        tag = el["tag"]
        el_type = el.get("type", "")
        role = el.get("role", "")
        text = el.get("text", "")
        name = el.get("name", "")
        placeholder = el.get("placeholder", "")
        href = el.get("href", "")
        value = el.get("value", "")
        aria = el.get("ariaLabel", "")
        options = el.get("options", [])

        # Build description
        if tag == "a":
            label = text or aria or href
            desc = f'[{idx}] link "{label}"'
            if href:
                desc += f" -> {href[:80]}"
        elif tag == "button" or role == "button":
            label = text or aria or "button"
            desc = f'[{idx}] button "{label}"'
        elif tag == "input":
            input_type = el_type or "text"
            desc = f"[{idx}] {input_type} input"
            if name:
                desc += f' name="{name}"'
            if placeholder:
                desc += f' placeholder="{placeholder}"'
            if aria:
                desc += f' label="{aria}"'
            if value:
                desc += f' value="{value}"'
        elif tag == "select":
            desc = f"[{idx}] dropdown"
            if name:
                desc += f' name="{name}"'
            if aria:
                desc += f' label="{aria}"'
            if options:
                opt_strs = [f'{o["value"]}:{o["text"]}' for o in options[:10]]
                desc += f' options=[{", ".join(opt_strs)}]'
            if value:
                desc += f' selected="{value}"'
        elif tag == "textarea":
            desc = f"[{idx}] textarea"
            if name:
                desc += f' name="{name}"'
            if placeholder:
                desc += f' placeholder="{placeholder}"'
            if aria:
                desc += f' label="{aria}"'
        else:
            label = text or aria or tag
            desc = f'[{idx}] {tag} "{label}"'
            if role:
                desc += f" role={role}"

        lines.append(desc)

    lines.append("")
    lines.append("Visible Text (truncated):")
    lines.append(state["visible_text"][:1500])

    return "\n".join(lines)
