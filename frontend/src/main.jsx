import React, { useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import { marked } from "marked";
import { api } from "./api";
import "./styles.css";

marked.setOptions({ gfm: true, breaks: false });

function App() {
  const [config, setConfig] = useState(null);
  const [course, setCourse] = useState(null);
  const [lesson, setLesson] = useState(null);
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    refresh();
  }, []);

  async function run(label, task) {
    setBusy(label);
    setError("");
    try {
      return await task();
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setBusy("");
    }
  }

  async function refresh(preferredLessonId = lesson?.id) {
    await run("读取课程文件", async () => {
      const [nextConfig, nextCourse] = await Promise.all([api.config(), api.course()]);
      setConfig(nextConfig);
      setCourse(nextCourse);
      const lessons = flattenLessons(nextCourse);
      const nextLessonId = preferredLessonId || lessons[0]?.id;
      if (nextLessonId) setLesson(await api.lesson(nextLessonId));
    });
  }

  async function openLesson(lessonId) {
    await run("打开课时", async () => setLesson(await api.lesson(lessonId)));
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <Brand />
        <CourseTree course={course} currentLessonId={lesson?.id} onOpen={openLesson} />
        <RuntimePanel config={config} course={course} onRefresh={() => refresh()} />
      </aside>
      <main className="main">
        <Status busy={busy} error={error} />
        {!course && <EmptyCourse />}
        {course && !lesson && <CourseOverview course={course} />}
        {lesson && <Workspace lesson={lesson} setLesson={setLesson} refreshCourse={refresh} />}
      </main>
    </div>
  );
}

function Brand() {
  return (
    <div className="brand">
      <span>LLM Tutor</span>
      <small>Local course</small>
    </div>
  );
}

function Status({ busy, error }) {
  return (
    <>
      {busy && <div className="notice">正在处理：{busy}</div>}
      {error && <pre className="error">{error}</pre>}
    </>
  );
}

function EmptyCourse() {
  return (
    <section className="emptyState">
      <h1>等待课程文件</h1>
      <p>让 Codex 或 Claude Code 按 `AGENTS.md` 在 `course/` 下生成课程文件，然后刷新页面。</p>
    </section>
  );
}

function CourseTree({ course, currentLessonId, onOpen }) {
  if (!course) return <div className="empty">还没有课程</div>;
  const lessons = flattenLessons(course);
  const completedCount = lessons.filter((item) => item.completed).length;
  return (
    <nav className="courseNav" aria-label="课程章节">
      <div className="courseSummary">
        <div>
          <p>Course</p>
          <h1>{course.title}</h1>
        </div>
        <span>{completedCount}/{lessons.length}</span>
      </div>
      <div className="progressTrack">
        <div style={{ width: `${lessons.length ? (completedCount / lessons.length) * 100 : 0}%` }} />
      </div>
      <div className="moduleList">
        {course.modules.map((module) => (
          <section className="moduleGroup" key={module.id}>
            <h2>{module.title}</h2>
            <ol>
              {module.lessons.map((item, index) => (
                <li key={item.id}>
                  <button className={currentLessonId === item.id ? "lessonLink active" : "lessonLink"} onClick={() => onOpen(item.id)}>
                    <span className={item.completed ? "statusDot done" : "statusDot"} />
                    <span className="lessonIndex">{String(index + 1).padStart(2, "0")}</span>
                    <span className="lessonTitle">{item.title}</span>
                    <span className={item.completed ? "lessonState done" : "lessonState"}>{item.completed ? "Done" : item.status}</span>
                  </button>
                </li>
              ))}
            </ol>
          </section>
        ))}
      </div>
    </nav>
  );
}

function RuntimePanel({ config, course, onRefresh }) {
  return (
    <div className="runtimePanel">
      <button className="refreshButton" onClick={onRefresh}>刷新课程</button>
      <details>
        <summary>本地运行信息</summary>
        {config ? (
          <div className="runtimeDetails">
            <div>
              <span>课程目录</span>
              <code>{config.course_dir}</code>
            </div>
            <div>
              <span>存储</span>
              <code>{config.storage}</code>
            </div>
            <div className="warning">Python 代码以本机权限运行</div>
          </div>
        ) : (
          <p className="muted">配置读取中</p>
        )}
      </details>
      {course?.research_markdown && (
        <details>
          <summary>Research source</summary>
          <Markdown content={course.research_markdown} compact />
        </details>
      )}
      {course?.locator_index_markdown && (
        <details>
          <summary>Locator index</summary>
          <Markdown content={course.locator_index_markdown} compact />
        </details>
      )}
    </div>
  );
}

function CourseOverview({ course }) {
  return (
    <section className="reader">
      <header className="pageHeader">
        <p>Course overview</p>
        <h1>{course.title}</h1>
      </header>
      <div className="docStack">
        <Markdown content={course.course_markdown || course.summary} />
        {course.plan_markdown && <ContentPanel title="Plan" content={course.plan_markdown} />}
      </div>
    </section>
  );
}

function Workspace({ lesson, setLesson, refreshCourse }) {
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState(lesson.markdown || "");

  useEffect(() => {
    setDraft(lesson.markdown || "");
  }, [lesson.id, lesson.markdown]);

  async function save() {
    const updated = await api.patchLesson(lesson.id, draft);
    setLesson(updated);
    setEditing(false);
  }

  async function toggleProgress() {
    const completed = !lesson.progress_markdown?.includes("status: `completed`");
    await api.setProgress(lesson.id, completed);
    await refreshCourse(lesson.id);
  }

  return (
    <section className="reader">
      <div className="lessonHeader">
        <div>
          <p>{lesson.module_title}</p>
          <h1>{lesson.title}</h1>
          <span>{lesson.objective}</span>
        </div>
        <div className="rowActions">
          <button onClick={toggleProgress}>{lesson.progress_markdown?.includes("completed") ? "标记未完成" : "标记完成"}</button>
          <button className="ghostButton" onClick={() => setEditing(!editing)}>{editing ? "取消编辑" : "编辑 Markdown"}</button>
        </div>
      </div>
      {editing ? (
        <div className="editorBlock">
          <textarea className="editor" value={draft} onChange={(event) => setDraft(event.target.value)} />
          <button onClick={save}>保存到 lesson.md</button>
        </div>
      ) : (
        <Markdown content={lesson.markdown} />
      )}
      <CodeBlocks lesson={lesson} setLesson={setLesson} />
      {lesson.quiz_markdown && <ContentPanel title="Quiz" content={lesson.quiz_markdown} />}
      {lesson.assignment_markdown && <ContentPanel title="Assignment" content={lesson.assignment_markdown} />}
      {lesson.references_markdown && <ContentPanel title="References" content={lesson.references_markdown} />}
    </section>
  );
}

function CodeBlocks({ lesson, setLesson }) {
  const [outputs, setOutputs] = useState({});
  if (!lesson.code_blocks?.length) return null;

  async function runCode(block) {
    const result = await api.runCode(lesson.id, block.code);
    setOutputs({ ...outputs, [block.id]: result });
    setLesson(await api.lesson(lesson.id));
  }

  return (
    <div className="contentPanel codePanel">
      <div className="panelTitle">
        <span>Code Lab</span>
        <small>{lesson.code_blocks.length} Python block(s)</small>
      </div>
      {lesson.code_blocks.map((block) => (
        <div className="codeBlock" key={block.id}>
          <div className="sectionHead">
            <strong>{block.id}</strong>
            <button onClick={() => runCode(block)}>运行</button>
          </div>
          <pre>{block.code}</pre>
          {outputs[block.id] && (
            <pre className={outputs[block.id].status === "completed" ? "output" : "error"}>
stdout:
{outputs[block.id].stdout}

stderr:
{outputs[block.id].stderr}

log:
{outputs[block.id].path}
            </pre>
          )}
        </div>
      ))}
    </div>
  );
}

function ContentPanel({ title, content }) {
  return (
    <div className="contentPanel">
      <div className="panelTitle">
        <span>{title}</span>
      </div>
      <Markdown content={content} />
    </div>
  );
}

function Markdown({ content, compact = false }) {
  const [copied, setCopied] = useState("");
  const html = marked.parse(injectVisibleLocators(stripFrontMatter(content || "")));

  async function handleClick(event) {
    const target = event.target.closest("[data-locator]");
    if (!target) return;
    const marker = target.getAttribute("data-locator");
    await navigator.clipboard.writeText(marker);
    setCopied(marker);
    window.setTimeout(() => setCopied(""), 1400);
  }

  return (
    <div className={compact ? "markdownShell compact" : "markdownShell"}>
      <article className="markdown-body" onClick={handleClick} dangerouslySetInnerHTML={{ __html: html }} />
      {copied && (
        <div className="inlineCopyNotice">
          已复制 <code>{copied}</code>
        </div>
      )}
    </div>
  );
}

function flattenLessons(course) {
  return course?.modules?.flatMap((module) => module.lessons || []) || [];
}

function stripFrontMatter(content) {
  return content.replace(/^---\n[\s\S]*?\n---\n?/, "");
}

function injectVisibleLocators(content) {
  return content.replace(/<!--\s*tutor:([a-zA-Z0-9_.:-]+#[a-zA-Z0-9_.-]+)\s*-->/g, (_, locator) => {
    const marker = `【${locator}】`;
    return `<button class="locatorBadge" data-locator="${marker}" title="复制给外部 agent">${marker}</button>`;
  });
}

createRoot(document.getElementById("root")).render(<App />);
