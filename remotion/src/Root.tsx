import React from "react";
import { Composition } from "remotion";
import { Short, ShortProps } from "./Short";

// Props come from <clip>/remotion_props.json (written by bounce/tools/story_render.py --remotion).
export const Root: React.FC = () => (
  <Composition
    id="Short"
    component={Short}
    durationInFrames={240}
    fps={24}
    width={1080}
    height={1920}
    defaultProps={{ fps: 24, width: 1080, height: 1920, frames: 240, captions: [], stickers: [] } as ShortProps}
    calculateMetadata={({ props }) => ({
      durationInFrames: props.frames,
      fps: props.fps,
      width: props.width,
      height: props.height,
    })}
  />
);
