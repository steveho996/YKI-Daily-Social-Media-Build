import React from "react";
import {
  AbsoluteFill,
  Audio,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { fontFamily } from "./fonts";
import type { Lesson, Scene, VideoProps } from "./schema";
import { planScenes, QUIZ_REVEAL_CLIP, type ScenePlan } from "./timing";

const C = {
  navy: "#071a3d",
  blue: "#0b3f91",
  white: "#ffffff",
  soft: "rgba(255,255,255,0.72)",
  accent: "#7ff0c8", // xanh cực quang
  yellow: "#ffd166",
  green: "#2ecc71",
  red: "#ff6b6b",
  card: "rgba(255,255,255,0.09)",
  cardBorder: "rgba(255,255,255,0.18)",
};

// ---------- helpers ----------

function useAppear(start: number, delay = 0) {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame: frame - start - delay, fps, config: { damping: 16, mass: 0.6 } });
}

const Appear: React.FC<{ at: number; delay?: number; dy?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({
  at,
  delay = 0,
  dy = 60,
  children,
  style,
}) => {
  const p = useAppear(at, delay);
  return (
    <div style={{ opacity: p, transform: `translateY(${(1 - p) * dy}px) scale(${0.92 + 0.08 * p})`, ...style }}>{children}</div>
  );
};

/** Chữ hiện từng từ một (kinetic text). */
const WordByWord: React.FC<{ text: string; at: number; perWord?: number; style?: React.CSSProperties; highlight?: string }> = ({
  text,
  at,
  perWord = 3,
  style,
  highlight,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const hl = (highlight ?? "").toLowerCase().split(/\s+/).filter(Boolean);
  const words = text.split(/\s+/);
  return (
    <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "0 0.28em", ...style }}>
      {words.map((w, i) => {
        const p = spring({ frame: frame - at - i * perWord, fps, config: { damping: 14, mass: 0.5 } });
        const bare = w.toLowerCase().replace(/[.,!?;:"'()]/g, "");
        const isHl = hl.some((h) => bare.startsWith(h.replace(/[.,!?;:"'()]/g, "").slice(0, Math.max(3, h.length - 2))));
        return (
          <span
            key={i}
            style={{
              display: "inline-block",
              opacity: p,
              transform: `translateY(${(1 - p) * 30}px)`,
              color: isHl ? C.accent : undefined,
            }}
          >
            {w}
          </span>
        );
      })}
    </div>
  );
};

const Chip: React.FC<{ children: React.ReactNode; color?: string }> = ({ children, color = C.accent }) => (
  <div
    style={{
      padding: "12px 28px",
      borderRadius: 999,
      border: `3px solid ${color}`,
      color,
      fontSize: 34,
      fontWeight: 600,
      letterSpacing: 1,
    }}
  >
    {children}
  </div>
);

// ---------- nền chuyển động ----------

const Background: React.FC = () => {
  const frame = useCurrentFrame();
  const blob = (x: number, y: number, r: number, color: string, speed: number, phase: number) => {
    const dx = Math.sin(frame / speed + phase) * 120;
    const dy = Math.cos(frame / (speed * 1.3) + phase) * 90;
    return (
      <div
        style={{
          position: "absolute",
          left: x + dx - r,
          top: y + dy - r,
          width: r * 2,
          height: r * 2,
          borderRadius: "50%",
          background: color,
          filter: "blur(120px)",
          opacity: 0.55,
        }}
      />
    );
  };
  return (
    <AbsoluteFill style={{ background: `linear-gradient(170deg, ${C.navy} 0%, ${C.blue} 100%)`, overflow: "hidden" }}>
      {blob(200, 300, 320, "#1fd1a5", 70, 0)}
      {blob(900, 900, 380, "#3a7bff", 90, 2)}
      {blob(300, 1650, 340, "#8a5cff", 80, 4)}
      {/* lưới chấm nhẹ */}
      <AbsoluteFill
        style={{
          backgroundImage: "radial-gradient(rgba(255,255,255,0.08) 2px, transparent 2px)",
          backgroundSize: "48px 48px",
        }}
      />
    </AbsoluteFill>
  );
};

const Header: React.FC<{ lesson: Lesson; channelName: string }> = ({ lesson, channelName }) => (
  <div
    style={{
      position: "absolute",
      top: 110,
      left: 0,
      right: 0,
      display: "flex",
      justifyContent: "center",
      gap: 20,
      fontSize: 34,
      fontWeight: 600,
      color: C.soft,
    }}
  >
    <span style={{ color: C.white }}>{channelName}</span>
    <span>·</span>
    <span>Päivä {lesson.day}</span>
  </div>
);

const ProgressBar: React.FC<{ total: number }> = ({ total }) => {
  const frame = useCurrentFrame();
  return (
    <div style={{ position: "absolute", bottom: 90, left: 90, right: 90, height: 12, borderRadius: 6, background: "rgba(255,255,255,0.15)" }}>
      <div style={{ width: `${(frame / total) * 100}%`, height: "100%", borderRadius: 6, background: C.accent }} />
    </div>
  );
};

// ---------- các cảnh ----------

const Intro: React.FC<{ lesson: Lesson; plan: ScenePlan }> = ({ lesson, plan }) => (
  <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: 90, gap: 50, textAlign: "center" }}>
    <Appear at={0}>
      <div style={{ display: "flex", gap: 20 }}>
        <Chip>YKI · {lesson.level}</Chip>
        <Chip color={C.yellow}>{lesson.exam_part}</Chip>
      </div>
    </Appear>
    <Appear at={4}>
      <div style={{ fontSize: 64, fontWeight: 600, color: C.soft }}>Ngày {lesson.day}</div>
    </Appear>
    <Appear at={8}>
      <div style={{ fontSize: 130, fontWeight: 800, lineHeight: 1.05, color: C.white }}>{lesson.topic_fi}</div>
    </Appear>
    <Appear at={12}>
      <div style={{ fontSize: 56, fontWeight: 600, color: C.accent }}>{lesson.topic_vi}</div>
    </Appear>
    <WordByWord text={lesson.hook_vi} at={plan.clipStarts[0] ?? 16} style={{ fontSize: 52, color: C.white, marginTop: 40, lineHeight: 1.3 }} />
  </AbsoluteFill>
);

const ItemScene: React.FC<{ lesson: Lesson; index: number; plan: ScenePlan }> = ({ lesson, index, plan }) => {
  const item = lesson.items[index];
  const [tWord, tVi, tEx] = [plan.clipStarts[0] ?? 0, plan.clipStarts[1] ?? 20, plan.clipStarts[2] ?? 40];
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: 80, textAlign: "center" }}>
      <Appear at={0} dy={20}>
        <div style={{ fontSize: 40, fontWeight: 600, color: C.soft, marginBottom: 40 }}>
          {index + 1} / {lesson.items.length}
        </div>
      </Appear>
      <div
        style={{
          width: "100%",
          padding: "80px 60px",
          borderRadius: 48,
          background: C.card,
          border: `3px solid ${C.cardBorder}`,
          display: "flex",
          flexDirection: "column",
          gap: 44,
        }}
      >
        <Appear at={tWord}>
          <div style={{ fontSize: 110, fontWeight: 800, color: C.white, lineHeight: 1.1 }}>{item.fi}</div>
        </Appear>
        <Appear at={tVi}>
          <div style={{ fontSize: 60, fontWeight: 600, color: C.yellow }}>{item.vi}</div>
        </Appear>
        <div style={{ height: 3, background: C.cardBorder, margin: "0 40px" }} />
        <WordByWord text={item.example_fi} at={tEx} highlight={item.fi} style={{ fontSize: 56, fontWeight: 600, color: C.white, lineHeight: 1.3 }} />
        <Appear at={tEx + 12} dy={20}>
          <div style={{ fontSize: 42, color: C.soft, lineHeight: 1.35 }}>{item.example_vi}</div>
        </Appear>
      </div>
    </AbsoluteFill>
  );
};

const TipScene: React.FC<{ lesson: Lesson; plan: ScenePlan }> = ({ lesson, plan }) => (
  <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: 90, gap: 60, textAlign: "center" }}>
    <Appear at={0}>
      <Chip color={C.yellow}>VINKKI · Mẹo thi YKI</Chip>
    </Appear>
    <WordByWord text={lesson.tip_vi} at={plan.clipStarts[0] ?? 6} perWord={2} style={{ fontSize: 66, fontWeight: 600, color: C.white, lineHeight: 1.35 }} />
  </AbsoluteFill>
);

const QuizScene: React.FC<{ lesson: Lesson; plan: ScenePlan }> = ({ lesson, plan }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const q = lesson.quiz;
  const thinkStart = plan.thinkStart ?? 60;
  const thinkFrames = plan.thinkFrames ?? 90;
  const revealAt = plan.clipStarts[QUIZ_REVEAL_CLIP] ?? thinkStart + thinkFrames;
  const revealed = frame >= revealAt;
  const answer = q.options[q.answer_index] ?? "";
  const [before = "", after = ""] = q.sentence_fi.split(/_{3,}/);
  const headMatch = after.match(/^\S*/);
  const afterHead = headMatch ? headMatch[0] : "";
  const afterRest = after.slice(afterHead.length);
  const secondsLeft = Math.ceil((thinkStart + thinkFrames - frame) / fps);
  const ring = interpolate(frame, [thinkStart, thinkStart + thinkFrames], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const thinking = frame >= thinkStart && !revealed;

  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: 80, gap: 56, textAlign: "center" }}>
      <Appear at={0}>
        <Chip>TESTI · Kiểm tra nhanh</Chip>
      </Appear>
      <Appear at={plan.clipStarts[0] ?? 4}>
        <div style={{ fontSize: 50, fontWeight: 600, color: C.soft }}>{q.question_vi}</div>
      </Appear>
      <Appear at={plan.clipStarts[1] ?? 20}>
        <div style={{ fontSize: 66, fontWeight: 800, color: C.white, lineHeight: 1.3 }}>
          {before}
          {/* chỗ trống + dấu câu ngay sau nó không được tách dòng */}
          <span style={{ whiteSpace: "nowrap" }}>
            <span
              style={{
                display: "inline-block",
                minWidth: 180,
                padding: "0 16px",
                borderBottom: `6px solid ${revealed ? C.green : C.accent}`,
                color: revealed ? C.green : "transparent",
              }}
            >
              {revealed ? answer : "___"}
            </span>
            {afterHead}
          </span>
          {afterRest}
        </div>
      </Appear>
      <div style={{ display: "flex", flexDirection: "column", gap: 26, width: "100%" }}>
        {q.options.map((opt, i) => {
          const correct = i === q.answer_index;
          const bg = revealed ? (correct ? C.green : "rgba(255,255,255,0.05)") : C.card;
          return (
            <Appear key={i} at={(plan.clipStarts[1] ?? 20) + 10} delay={i * 5} dy={40}>
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 30,
                  padding: "30px 44px",
                  borderRadius: 32,
                  background: bg,
                  border: `3px solid ${revealed && correct ? C.green : C.cardBorder}`,
                  fontSize: 54,
                  fontWeight: 600,
                  color: revealed && !correct ? "rgba(255,255,255,0.35)" : C.white,
                  textAlign: "left",
                }}
              >
                <span style={{ color: revealed && correct ? C.navy : C.accent, fontWeight: 800 }}>{"ABC"[i]}</span>
                {opt}
              </div>
            </Appear>
          );
        })}
      </div>
      <div style={{ height: 170, display: "flex", alignItems: "center", justifyContent: "center" }}>
        {thinking ? (
          <div style={{ position: "relative", width: 150, height: 150 }}>
            <svg width={150} height={150} style={{ transform: "rotate(-90deg)" }}>
              <circle cx={75} cy={75} r={64} stroke="rgba(255,255,255,0.15)" strokeWidth={12} fill="none" />
              <circle
                cx={75}
                cy={75}
                r={64}
                stroke={C.yellow}
                strokeWidth={12}
                fill="none"
                strokeDasharray={2 * Math.PI * 64}
                strokeDashoffset={(1 - ring) * 2 * Math.PI * 64}
                strokeLinecap="round"
              />
            </svg>
            <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 70, fontWeight: 800, color: C.white }}>
              {Math.max(secondsLeft, 1)}
            </div>
          </div>
        ) : revealed ? (
          <Appear at={revealAt + 6} dy={20}>
            <div style={{ fontSize: 44, color: C.white, lineHeight: 1.35 }}>{q.explanation_vi}</div>
          </Appear>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

const Outro: React.FC<{ lesson: Lesson; channelName: string; plan: ScenePlan }> = ({ lesson, channelName, plan }) => {
  const frame = useCurrentFrame();
  const pulse = 1 + Math.sin(frame / 6) * 0.03;
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: 90, gap: 60, textAlign: "center" }}>
      <WordByWord text={lesson.cta_vi} at={plan.clipStarts[0] ?? 0} style={{ fontSize: 76, fontWeight: 800, color: C.white, lineHeight: 1.25 }} />
      <Appear at={10}>
        <div
          style={{
            transform: `scale(${pulse})`,
            padding: "34px 70px",
            borderRadius: 999,
            background: C.accent,
            color: C.navy,
            fontSize: 54,
            fontWeight: 800,
          }}
        >
          Đăng ký kênh
        </div>
      </Appear>
      <Appear at={18}>
        <div style={{ fontSize: 44, color: C.soft }}>Mỗi ngày một bài · Nähdään huomenna!</div>
      </Appear>
    </AbsoluteFill>
  );
};

function renderScene(scene: Scene, plan: ScenePlan, props: VideoProps) {
  switch (scene.kind) {
    case "intro":
      return <Intro lesson={props.lesson} plan={plan} />;
    case "item":
      return <ItemScene lesson={props.lesson} index={scene.index} plan={plan} />;
    case "tip":
      return <TipScene lesson={props.lesson} plan={plan} />;
    case "quiz":
      return <QuizScene lesson={props.lesson} plan={plan} />;
    case "outro":
      return <Outro lesson={props.lesson} channelName={props.channelName} plan={plan} />;
  }
}

/** Mỗi cảnh trượt vào nhẹ ở đầu và mờ đi ở cuối. */
const SceneWrap: React.FC<{ duration: number; children: React.ReactNode }> = ({ duration, children }) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 6, duration - 6, duration], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return <AbsoluteFill style={{ opacity }}>{children}</AbsoluteFill>;
};

export const YkiShort: React.FC<VideoProps> = (props) => {
  const { plans, total } = planScenes(props.scenes);
  return (
    <AbsoluteFill style={{ fontFamily, color: C.white }}>
      <Background />
      {props.music ? <Audio src={staticFile(props.music)} volume={0.12} loop /> : null}
      {props.scenes.map((scene, i) => {
        const plan = plans[i];
        return (
          <Sequence key={i} from={plan.from} durationInFrames={plan.duration}>
            <SceneWrap duration={plan.duration}>{renderScene(scene, plan, props)}</SceneWrap>
            {scene.clips.map((clip, j) =>
              clip.audio ? (
                <Sequence key={j} from={plan.clipStarts[j]} durationInFrames={plan.clipFrames[j] + 15}>
                  <Audio src={staticFile(clip.audio)} />
                </Sequence>
              ) : null,
            )}
          </Sequence>
        );
      })}
      <Header lesson={props.lesson} channelName={props.channelName} />
      <ProgressBar total={total} />
    </AbsoluteFill>
  );
};
