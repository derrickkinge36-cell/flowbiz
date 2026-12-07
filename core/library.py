"""In-app business library: the playbook, service, sales, admin and launch documents in docs/, rendered read-only."""
import html
import re
from pathlib import Path

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import render
from django.utils.safestring import mark_safe

SECTIONS = [("playbook", "Business playbook"), ("services", "Service playbooks"), ("sales", "Acquisition toolkit"),
            ("delivery", "Client lifecycle"), ("admin", "Commercial and admin"), ("readiness", "Kenya readiness"), ("", "Launch and system")]
ROOT_DOCS = ["LAUNCH_BOOK.md", "READINESS_MATRIX.md", "PILOT_CHECKLIST.md", "SECURITY_PRIVACY.md", "AGENT_PERMISSIONS.md",
             "ARCHITECTURE.md", "INTEGRATIONS_AND_DEPLOYMENT.md", "BUILD_LOG.md"]
STATUSES = ["DRAFT", "READY FOR DERRICK", "NEEDS PROFESSIONAL REVIEW", "APPROVED", "RETIRED", "REFERENCE"]


def docs_root():
    return Path(settings.BASE_DIR) / "docs"


def doc_status(path):
    for line in path.read_text(encoding="utf-8").splitlines()[:8]:
        m = re.match(r"^Status:\s*(.+)$", line.strip())
        if m:
            return m.group(1).strip()
    return "REFERENCE"


def doc_title(path):
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return path.stem


def list_docs():
    root = docs_root()
    out = []
    for key, label in SECTIONS:
        files = [root / n for n in ROOT_DOCS if (root / n).exists()] if not key else sorted((root / key).glob("*.md"))
        out.append({"key": key, "label": label, "docs": [{"rel": f.relative_to(root).as_posix(), "title": doc_title(f),
                                                            "status": doc_status(f)} for f in files]})
    return out


def _inline(text):
    text = html.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    return text


def render_markdown(md):
    """Small, safe renderer (everything escaped): headings, lists, checkboxes, tables, code blocks, paragraphs."""
    out, para, in_list, in_code, table = [], [], None, False, []

    def flush():
        nonlocal para, in_list, table
        if para:
            out.append("<p>" + " ".join(_inline(p) for p in para) + "</p>")
            para = []
        if in_list:
            out.append(f"</{in_list}>")
            in_list = None
        if table:
            rows = [r for r in table if not re.match(r"^\|[\s:|-]+\|$", r)]
            cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
            body = "".join("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>" for r in cells[1:])
            head = "<tr>" + "".join(f"<th scope='col'>{_inline(c)}</th>" for c in cells[0]) + "</tr>" if cells else ""
            out.append(f"<div class='fb-table'><table><thead>{head}</thead><tbody>{body}</tbody></table></div>")
            table = []

    for line in md.splitlines():
        if line.startswith("```"):
            flush()
            out.append("</code></pre>" if in_code else "<pre><code>")
            in_code = not in_code
            continue
        if in_code:
            out.append(html.escape(line) + "\n")
            continue
        s = line.strip()
        if s.startswith("|"):
            if para or in_list:
                p, t = para, table
                flush()
                table = t
            table.append(s)
            continue
        elif table:
            flush()
        m = re.match(r"^(#{1,4})\s+(.*)$", s)
        lm = re.match(r"^(?:[-*]|\d+\.)\s+(.*)$", s)
        if m:
            flush()
            n = len(m.group(1))
            out.append(f"<h{n + 1}>{_inline(m.group(2))}</h{n + 1}>")
        elif lm:
            if para:
                out.append("<p>" + " ".join(_inline(p) for p in para) + "</p>")
                para = []
            tag = "ol" if re.match(r"^\d+\.", s) else "ul"
            if in_list != tag:
                if in_list:
                    out.append(f"</{in_list}>")
                out.append(f"<{tag}>")
                in_list = tag
            item = lm.group(1)
            item = re.sub(r"^\[ \]\s*", "&#9744; ", _inline(item)) if item.startswith("[ ]") else _inline(item)
            item = item.replace("[x] ", "&#9745; ", 1)
            out.append(f"<li>{item}</li>")
        elif not s:
            flush()
        else:
            if in_list:
                out.append(f"</{in_list}>")
                in_list = None
            para.append(s)
    flush()
    if in_code:
        out.append("</code></pre>")
    return mark_safe("".join(out))


@login_required
def library_index(request):
    return render(request, "workspace/library.html", {"sections": list_docs()})


@login_required
def library_doc(request, rel):
    root = docs_root().resolve()
    path = (root / rel).resolve()
    if root not in path.parents or path.suffix != ".md" or not path.is_file():
        raise Http404
    return render(request, "workspace/library_doc.html", {"title": doc_title(path), "status": doc_status(path), "rel": rel,
                                                          "body": render_markdown(path.read_text(encoding="utf-8"))})
