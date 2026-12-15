import React from "react";
import { Composition } from "remotion";
import { YkiShort } from "./YkiShort";
import { FPS, HEIGHT, WIDTH, planScenes } from "./timing";
import type { VideoProps } from "./schema";
import { lessonToSilentScenes } from "./silent";
import sample from "../examples/day-01.json";

const defaultProps: VideoProps = {
  lesson: sample as VideoProps["lesson"],
  scenes: lessonToSilentScenes(sample as VideoProps["lesson"]),
  channelName: "YKI mỗi ngày",
  music: null,
};

export const RemotionRoot: React.FC = () => (
  <Composition
    id="YkiShort"
    component={YkiShort as unknown as React.FC<Record<string, unknown>>}
    width={WIDTH}
    height={HEIGHT}
    fps={FPS}
    durationInFrames={planScenes(defaultProps.scenes).total}
    defaultProps={defaultProps as unknown as Record<string, unknown>}
    calculateMetadata={({ props }) => ({
      durationInFrames: planScenes((props as unknown as VideoProps).scenes).total,
    })}
  />
);
