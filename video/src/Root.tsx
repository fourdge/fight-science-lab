import React from "react";
import { Composition, Folder, Still } from "remotion";
import storyboardRaw from "./data/storyboard.json";
import { Film3dNoTimeToThink, noTimeToThink3dScene } from "./compositions/Film3dNoTimeToThink";
import { Film3dSixtySeconds, sixtySeconds3dScene } from "./compositions/Film3dSixtySeconds";
import { Film3dTheMirror, theMirror3dScene } from "./compositions/Film3dTheMirror";
import { Film3dNineRoundsGone, nineRoundsGone3dScene } from "./compositions/Film3dNineRoundsGone";
import { Film3dWeGotItWrong, weGotItWrong3dScene } from "./compositions/Film3dWeGotItWrong";
import { Film3dTheBill, theBill3dScene } from "./compositions/Film3dTheBill";
import { Film3dTheScare, theScare3dScene } from "./compositions/Film3dTheScare";
import { Film3dTooLate, tooLate3dScene } from "./compositions/Film3dTooLate";
import { Film3dTwoEndings, twoEndings3dScene } from "./compositions/Film3dTwoEndings";
import { Film3dWhatWeKnow, whatWeKnow3dScene } from "./compositions/Film3dWhatWeKnow";
import { PilotScenes1And2 } from "./compositions/PilotScenes1And2";
import { Thumbnail } from "./compositions/Thumbnail";
import type { StoryboardData } from "./types";

const storyboard = storyboardRaw as StoryboardData;
const FPS = storyboard.fps;
const WIDTH = storyboard.width;
const HEIGHT = storyboard.height;

const pilotDurationFrames = Math.round(storyboard.pilot_duration_seconds * FPS);
const scene01 = storyboard.scenes.find((s) => s.scene_id === "scene_01");
const scene02 = storyboard.scenes.find((s) => s.scene_id === "scene_02");
const scene01Frames = Math.round((scene01?.estimated_duration_sec ?? 42) * FPS);
const scene02Frames = Math.round((scene02?.estimated_duration_sec ?? 43) * FPS);

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="PilotScenes1And2"
        component={PilotScenes1And2}
        durationInFrames={pilotDurationFrames}
        fps={FPS}
        width={WIDTH}
        height={HEIGHT}
        defaultProps={{
          showTelemetryGrid: true,
          showCaptions: true,
          sceneFilter: "all",
        }}
      />

      <Still id="thumbnail" component={Thumbnail} width={1280} height={720} />

      <Folder name="Film3d">
        <Composition
          id="film3d-nine-rounds-gone"
          component={Film3dNineRoundsGone}
          durationInFrames={Math.round(nineRoundsGone3dScene.duration_sec * nineRoundsGone3dScene.fps)}
          fps={nineRoundsGone3dScene.fps}
          width={nineRoundsGone3dScene.width}
          height={nineRoundsGone3dScene.height}
          defaultProps={{ showCaptions: true }}
        />
        <Composition
          id="film3d-too-late"
          component={Film3dTooLate}
          durationInFrames={Math.round(tooLate3dScene.duration_sec * tooLate3dScene.fps)}
          fps={tooLate3dScene.fps}
          width={tooLate3dScene.width}
          height={tooLate3dScene.height}
          defaultProps={{ showCaptions: true }}
        />
        <Composition
          id="film3d-the-mirror"
          component={Film3dTheMirror}
          durationInFrames={Math.round(theMirror3dScene.duration_sec * theMirror3dScene.fps)}
          fps={theMirror3dScene.fps}
          width={theMirror3dScene.width}
          height={theMirror3dScene.height}
          defaultProps={{ showCaptions: true }}
        />
        <Composition
          id="film3d-no-time-to-think"
          component={Film3dNoTimeToThink}
          durationInFrames={Math.round(noTimeToThink3dScene.duration_sec * noTimeToThink3dScene.fps)}
          fps={noTimeToThink3dScene.fps}
          width={noTimeToThink3dScene.width}
          height={noTimeToThink3dScene.height}
          defaultProps={{ showCaptions: true }}
        />
        <Composition
          id="film3d-sixty-seconds"
          component={Film3dSixtySeconds}
          durationInFrames={Math.round(sixtySeconds3dScene.duration_sec * sixtySeconds3dScene.fps)}
          fps={sixtySeconds3dScene.fps}
          width={sixtySeconds3dScene.width}
          height={sixtySeconds3dScene.height}
          defaultProps={{ showCaptions: true }}
        />
        <Composition
          id="film3d-we-got-it-wrong"
          component={Film3dWeGotItWrong}
          durationInFrames={Math.round(weGotItWrong3dScene.duration_sec * weGotItWrong3dScene.fps)}
          fps={weGotItWrong3dScene.fps}
          width={weGotItWrong3dScene.width}
          height={weGotItWrong3dScene.height}
          defaultProps={{ showCaptions: true }}
        />
        <Composition
          id="film3d-the-bill"
          component={Film3dTheBill}
          durationInFrames={Math.round(theBill3dScene.duration_sec * theBill3dScene.fps)}
          fps={theBill3dScene.fps}
          width={theBill3dScene.width}
          height={theBill3dScene.height}
          defaultProps={{ showCaptions: true }}
        />
        <Composition
          id="film3d-two-endings"
          component={Film3dTwoEndings}
          durationInFrames={Math.round(twoEndings3dScene.duration_sec * twoEndings3dScene.fps)}
          fps={twoEndings3dScene.fps}
          width={twoEndings3dScene.width}
          height={twoEndings3dScene.height}
          defaultProps={{ showCaptions: true }}
        />
        <Composition
          id="film3d-what-we-know"
          component={Film3dWhatWeKnow}
          durationInFrames={Math.round(whatWeKnow3dScene.duration_sec * whatWeKnow3dScene.fps)}
          fps={whatWeKnow3dScene.fps}
          width={whatWeKnow3dScene.width}
          height={whatWeKnow3dScene.height}
          defaultProps={{ showCaptions: true }}
        />
        <Composition
          id="film3d-the-scare"
          component={Film3dTheScare}
          durationInFrames={Math.round(theScare3dScene.duration_sec * theScare3dScene.fps)}
          fps={theScare3dScene.fps}
          width={theScare3dScene.width}
          height={theScare3dScene.height}
          defaultProps={{ showCaptions: true }}
        />
      </Folder>

      <Folder name="Scenes">
        <Composition
          id="Scene01PeakWindow"
          component={PilotScenes1And2}
          durationInFrames={scene01Frames}
          fps={FPS}
          width={WIDTH}
          height={HEIGHT}
          defaultProps={{
            showTelemetryGrid: true,
            showCaptions: true,
            sceneFilter: "scene_01",
          }}
        />
        <Composition
          id="Scene02HicksLaw"
          component={PilotScenes1And2}
          durationInFrames={scene02Frames}
          fps={FPS}
          width={WIDTH}
          height={HEIGHT}
          defaultProps={{
            showTelemetryGrid: true,
            showCaptions: true,
            sceneFilter: "scene_02",
          }}
        />
      </Folder>
    </>
  );
};
