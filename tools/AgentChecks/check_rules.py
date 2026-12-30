"""Read-only repository checks. Python 3.11+ and PowerShell 7, no network."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
BASE = "tools/AgentChecks/"
AGENTS = "AGENTS.md"
GUIDE = "docs/Markdown-Regeln.md"
SKILLS = ".agents/skills"
REPORT = ["Ergebnis", "Geänderte Dateien", "Verifikation", "Changelog",
          "Versionskontrolle", "Manuelle Tests", "Offene Punkte"]
GROUPS = ["Catalogs", "Managed rules", "Required rules", "Completion report",
          "Markdown", "Skills", "Dependencies", "PowerShell", "Privacy", "Duplicates"]
SKILL = re.compile(r"(?<![\w-])(?:morima-|fs25-|modplaceabletoolkit-)[a-z0-9-]+(?![\w-])")
SECRET = re.compile(r"(?i)(?:[a-z]:[\\/]users[\\/]|/home/[^/ ]+/|/users/[^/ ]+/|"
                    r"github_pat_|gh[pousr]_[\w-]{10,}|-----BEGIN .*PRIVATE KEY|"
                    r"\b(?:password|secret|api[_-]?key|token)\s*[:=]\s*\S+)")
COMMAND = re.compile(r"(?<![\w./-])(?:\./)?([\w./-]+\.ps1)\b([^`\n]*)", re.I)


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def safe(root, rel):
    path = root / rel
    if not path.is_relative_to(root) or ".." in path.parts or path.anchor != root.anchor:
        return False
    while path != root:
        if path.is_symlink() or (path.exists() and getattr(path.stat(), "st_file_attributes", 0) & 1024):
            return False
        path = path.parent
    return True


def read(root, rel):
    if Path(rel).is_absolute() or not safe(root, rel):
        raise ValueError("Redirected input")
    return (root / rel).read_text(encoding="utf-8-sig")


def similarity(a, b):
    return len(a & b) / max(1, len(a | b))


def metadata(text):
    # Repository YAML profile: two distinct, single-line plain string fields.
    lines = text.splitlines()
    if len(lines) < 5 or lines[0] != "---" or lines[3] != "---" or not any(x.strip() for x in lines[4:]):
        return {}
    data = {}
    for line in lines[1:3]:
        match = re.fullmatch(r"(name|description): +([\w][^#\t\r\n]*)", line)
        if not match or re.search(r":(?:\s|$)|[\x00-\x1f]", match[2]):
            return {}
        value = match[2].strip()
        if not value[0].isalpha() or value.lower() in ("null", "true", "false", "yes", "no", "on", "off"):
            return {}
        data[match[1]] = value
    return data if set(data) == {"name", "description"} else {}


def cycle(graph):
    active, done = set(), set()

    def visit(node):
        if node in active:
            return True
        if node in done:
            return False
        active.add(node)
        if any(visit(child) for child in graph.get(node, ())):
            return True
        active.remove(node)
        done.add(node)
        return False

    return any(visit(node) for node in graph)


def inspect_parameters(root, calls, issue):
    if not calls:
        return
    files = {command for _, _, command, _ in calls}
    process = subprocess.run(
        ["pwsh", "-NoProfile", "-NonInteractive", "-File", str(HERE / "parameters.ps1")],
        input=json.dumps(sorted(files)), capture_output=True, encoding="utf-8", cwd=root, timeout=60)
    if process.returncode:
        raise ValueError("PowerShell parser failed")
    declared = json.loads(process.stdout)
    for path, line, command, names in calls:
        if command not in declared or not names.issubset({p.lower() for p in declared[command]}):
            issue("PowerShell", path, line, "PS-001 Check the documented command and its parameters")


def audit(root, issue):
    def load(rel):
        try:
            return read(root, rel)
        except (OSError, ValueError):
            issue("Skills" if rel.startswith(SKILLS) else "Managed rules", rel, 1,
                  "FILE-001 Restore missing file or correct UTF-8 and path")
            return ""

    lock = load(BASE + "AgentRules.sha256")
    catalogs = {}
    for name in ("RuleCatalog", "SkillCatalog"):
        rel = BASE + name + ".json"
        raw = load(rel)
        if not raw or len(lock.splitlines()) != 2 or f"{digest(raw)}  {name}.json" not in lock.splitlines():
            issue("Catalogs", rel, 1, "CAT-001 Restore the synchronized catalog and checksum")
            return
        catalogs[name] = json.loads(raw)
    rules, skills = catalogs.values()
    if rules["schema"] != 1 or skills["schema"] != 1 or rules["project"] != skills["project"]:
        issue("Catalogs", BASE + "RuleCatalog.json", 1, "CAT-002 Update both catalogs together")
    project = os.getenv("GITHUB_REPOSITORY", "").split("/")[-1]
    if root == HERE.parents[1] and project and project != rules["project"]:
        issue("Catalogs", BASE + "RuleCatalog.json", 1, "CAT-005 Use the catalog for this repository")
    for name, sha in rules["files"].items():
        if digest(load(name)) != sha:
            issue("Catalogs", name, 1, "CAT-003 Synchronize the check scripts")

    agents = load(AGENTS)
    docs = {AGENTS: agents}
    markers = re.findall(r"(?m)^<!-- (BEGIN|END) MANAGED: ([^ ]+) -->$", agents)
    expected = [(kind, key) for key in rules["blocks"] for kind in ("BEGIN", "END")]
    if markers != expected or agents.count("MANAGED:") != len(expected):
        issue("Managed rules", AGENTS, 1, "BLOCK-001 Restore missing, extra or reordered sections")
    sources = {}
    for key, sha in rules["blocks"].items():
        start = f"<!-- BEGIN MANAGED: {key} -->\n\n"
        body = agents.partition(start)[2].partition(f"\n\n<!-- END MANAGED: {key} -->")[0]
        line = agents[:max(0, agents.find(start))].count("\n") + 1
        sources[key] = (AGENTS, body, line)
        if digest(body) != sha:
            issue("Managed rules", AGENTS, line, "BLOCK-002 Synchronize " + key)
    if digest(load(GUIDE)) != rules["guide"]:
        issue("Markdown", GUIDE, 1, "MD-001 Restore the approved Markdown guide")
    report = agents.partition("## Abschluss\n")[2].partition("```")[0]
    if (len(re.findall(r"(?m)^## Abschluss$", agents)) != 1 or
            re.findall(r"(?m)^### (.*)$", report) != REPORT):
        issue("Completion report", AGENTS, 1, "REPORT-001 Restore all seven headings in order")

    names = set(skills["local"])
    known = names | set(skills["external"])
    if len(known) != len(skills["local"]) + len(skills["external"]):
        issue("Skills", BASE + "SkillCatalog.json", 1, "SKILL-001 Remove duplicate names")
    folder = root / SKILLS
    if not safe(root, SKILLS):
        raise ValueError("Redirected skill folder")
    present = {d.name for d in folder.iterdir() if d.is_dir()} if folder.exists() else set()
    if present != names:
        issue("Skills", SKILLS, 1, "SKILL-002 Match skill directories to the reviewed catalog")
    descriptions, graph, calls = {}, {}, []
    for name in sorted(names | present):
        rel = f"{SKILLS}/{name}/SKILL.md"
        body = docs[rel] = load(rel)
        data = metadata(body)
        if data.get("name") in descriptions:
            issue("Skills", rel, 2, "SKILL-001 Use a unique skill name")
        if (not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64 or
                data.get("name") != name or not 1 <= len(data.get("description", "")) <= 1024):
            issue("Skills", rel, 1, "SKILL-003 Check YAML name, description, directory and body")
        else:
            words = set(re.findall(r"\w+", data["description"].lower()))
            if any(similarity(words, prev) >= .85 for prev in descriptions.values()):
                issue("Skills", rel, 3, "SKILL-004 Review overlapping descriptions", True)
            descriptions[name] = words
        sources[name] = (rel, body, 1)
        graph[name] = set()
    sources[rules["project"]] = (AGENTS, agents, 1)
    for code, rule in rules["rules"].items():
        path, fragment, line = sources.get(rule["source"], (AGENTS, "", 1))
        normalized = " ".join(re.sub(r"<!--.*?-->", "", fragment, flags=re.S).split())
        if not rule["required"] or any(s not in normalized for s in rule["required"]):
            issue("Required rules", path, line, code + " Restore required wording in " + rule["section"])

    seen = {}
    for rel, body in docs.items():
        owner = Path(rel).parent.name if rel != AGENTS else None
        fenced = False
        for number, line in enumerate(body.splitlines(), 1):
            if line.startswith("```"):
                fenced = not fenced
                continue
            local_path = re.search(r"(?i)(?<![a-z])[a-z]:[\\/]|\\\\[^\\\s]+\\", line)
            approved = rel == AGENTS and digest(line) in rules["approvedPathLines"]
            if (SECRET.search(line) or (rules["public"] and
                    (re.search(r"(?i)\bmorima(?:tools\b|-[a-z])", line) or (local_path and not approved)))):
                issue("Privacy", rel, number, "PRIVATE-001 Remove private references or sensitive values")
            for code, rule in rules["rules"].items():
                if any(word.casefold() in line.casefold() for word in rule["forbidden"]):
                    issue("Required rules", rel, number, code + " Remove conflicting wording")
            for command in COMMAND.finditer(line):
                file, args = command.groups()
                if ".." in Path(file).parts or file in skills["externalCommands"]:
                    continue
                if "/" not in file:
                    continue
                if not safe(root, file) or not (root / file).is_file():
                    issue("PowerShell", rel, number, "PS-002 Restore the referenced script")
                    continue
                params = set(re.findall(r"(?<!\S)-([a-zA-Z]\w*)\b", args)) if args.lstrip().startswith("-") else set()
                calls.append((rel, number, file, {s.lower() for s in params}))
            if fenced:
                continue
            for url in re.findall(r"\[[^\]\n]*\]\(([^)\n]+)\)", line):
                if url.startswith(("https://", "http://", "mailto:", "#")):
                    continue
                target = (root / rel).parent / unquote(url.split("#")[0])
                target = Path(os.path.abspath(target))
                if not safe(root, target) or not target.exists():
                    issue("Markdown", rel, number, "MD-002 Correct local link target")
            for ref in SKILL.findall(line):
                if ref not in known:
                    issue("Dependencies", rel, number, "REF-001 Use a catalogued skill")
                elif owner and not line.startswith(("name:", "#", "description:")):
                    graph[owner].add(ref)
            if line.startswith(("#", "name:", "description:", "<!--")):
                continue
            text = " ".join(re.findall(r"\w+", re.sub(r"^\d+\.", "", line.casefold())))
            if len(text) < 55:
                continue
            words = set(text.split())
            if text in seen:
                issue("Duplicates", rel, number, "DUP-001 Consolidate identical rule")
            elif len(words) >= 10 and any(similarity(words, prev) >= .85 for prev in seen.values()):
                issue("Duplicates", rel, number, "DUP-002 Review similar rules", True)
            seen[text] = words
    if cycle(graph):
        issue("Dependencies", SKILLS, 1, "REF-002 Break the circular skill reference")
    inspect_parameters(root, calls, issue)


def main(root):
    results = {group: [] for group in GROUPS}
    errors = []

    def issue(group, path, line, message, warning=False):
        level = "warning" if warning else "error"
        results[group].append(level)
        if not warning:
            errors.append(group)
        # No source excerpts or untrusted command strings in annotations.
        path = re.sub(r"[^a-zA-Z0-9_./-]", "_", path)
        message = re.sub(r"[%\r\n]", " ", message)
        print(f"::{level} file={path},line={line}::{message}")

    try:
        audit(root, issue)
    except (ValueError, KeyError, AttributeError, TypeError, OSError, subprocess.SubprocessError):
        issue("Catalogs", BASE + "RuleCatalog.json", 1, "CAT-004 Check inputs, schema and parser availability")
    rows = ["## Agent rules", "", "| Check | Result |", "| --- | --- |"]
    for group, findings in results.items():
        status = "Failed" if "error" in findings else "Review" if findings else "OK"
        if status == "OK" and "Catalogs" in errors:
            status = "Unconfirmed"
        rows.append(f"| {group} | {status} |")
    rows[0] += " — " + re.sub(r"[^a-zA-Z0-9_.-]", "_", root.name)
    summary = "\n".join(rows) + "\n"
    print(summary)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as stream:
            stream.write(summary)
    return int(bool(errors))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(HERE.parents[1]))
