from manimlib import *
import numpy as np

from typing import Callable, Iterator, Union, Tuple, Optional, Any, List

DefaultFont = "Consolas"

class SurroundingRoundedRectangle(RoundedRectangle):
    def __init__(
        self,
        mobject: Mobject,
        buff: float = SMALL_BUFF,
        color = WHITE,
        **kwargs
    ):
        width = mobject.get_width() + buff
        height = mobject.get_height() + buff
        super().__init__(width=width, height=height, color=color, **kwargs)
        self.buff = buff
        self.surround(mobject)
        if mobject.is_fixed_in_frame():
            self.fix_in_frame()

    def surround(self, mobject, buff=None):
        self.mobject = mobject
        self.buff = buff if buff is not None else self.buff
        super().surround(mobject, self.buff)
        return self

    def set_buff(self, buff):
        self.buff = buff
        self.surround(self.mobject)
        return self

    def getTargetShape(self, mobject, buff: Optional[float] = None):
        targetBuff = buff if buff is not None else self.buff
        return np.array(mobject.get_shape()) + 2 * targetBuff

class TimedAnimationGroup(AnimationGroup):
    def __init__(
        self,
        animations: Animation,
        timings: Optional[List[float]] = None,
        **kwargs
    ):
        if timings != None:
            self.timings = timings

        super().__init__(*animations, lag_ratio=0, **kwargs)

    def build_animations_with_timings(self, lag_ratio: float) -> None:
        """
        Creates a list of triplets of the form
        (anim, start_time, end_time)
        """
        validTimings = self.timings != None

        self.anims_with_timings = []
        curr_time = 0
        for index, anim in enumerate(self.animations):
            explicitTiming = self.timings[index] if (validTimings and index <= len(self.timings)) else -1
            start_time = explicitTiming if explicitTiming >= 0 else curr_time
            end_time = start_time + anim.get_run_time()
            self.anims_with_timings.append(
                (anim, start_time, end_time)
            )
            # Start time of next animation is based on the lag_ratio
            curr_time = interpolate(
                start_time, end_time, lag_ratio
            )

class TextBoxGroup(VGroup):
    def __init__(
        self,
        text="",
        font=DefaultFont,
        fontSize=12,
        fontColor=WHITE,
        buffer=MED_SMALL_BUFF,
        boxBorderColor=WHITE,
        cornerRadius=0.25,
        boxArgs: Optional[dict] = None,
        **kwargs):
        super().__init__(**kwargs)

        boxArgsDict = {}
        if boxArgs != None:
            boxArgsDict.update(boxArgs)

        self.text = Text(text, font=font, font_size=fontSize, stroke_color=fontColor)
        self.textBox = SurroundingRoundedRectangle(self.text, buffer, boxBorderColor, corner_radius=cornerRadius, **boxArgsDict)

        super().add(self.text)
        super().add(self.textBox)

    def ShowCreation(self, *args, **kwargs):
        return AnimationGroup(ShowCreation(self.text, *args, **kwargs), FadeIn(self.textBox, *args, **kwargs))

class NCurvedArrow(ArcBetweenPoints):
    def __init__(
        self,
        startPoint,
        endPoint,
        tipWidth = DEFAULT_ARROW_TIP_WIDTH / 2,
        tipLength = DEFAULT_ARROW_TIP_LENGTH / 2,
        **kwargs
    ):
        super().__init__(startPoint, endPoint, **kwargs)
        self.add_tip(width=tipWidth, length=tipLength)

class NCurvedDoubleArrow(VGroup):
    def __init__(
        self,
        startPoint,
        endPoint,
        tipWidth = DEFAULT_ARROW_TIP_WIDTH / 2,
        tipLength = DEFAULT_ARROW_TIP_LENGTH / 2,
        **kwargs
    ):
        super().__init__()

        arrowDir = endPoint - startPoint
        startOffset = arrowDir * (tipLength / 2)
        self.arrows= [NCurvedArrow(startPoint + startOffset, endPoint, tipWidth, tipLength, **kwargs),
                      NCurvedArrow(endPoint - startOffset, startPoint, tipWidth, tipLength, **kwargs)]

        self.add(*self.arrows)

    def ShowCreation(self, *args, **kwargs):
        return AnimationGroup(*[ShowCreation(arrow, *args, **kwargs) for arrow in self.arrows])


class NScene(Scene):
    def HighlightObjects(self, *objects, fade=0.5, fadeTime=0.5, highlightTime=1):
        for highlightObject in objects:
            self.remove(highlightObject)

        fadeAnims = []
        for object in self.mobjects:
            object.save_state()
            fadeAnims.append(object.animate.fade(fade))

        for highlightObject in objects:
            self.add(highlightObject)

        self.play(*fadeAnims, run_time=fadeTime)

        self.wait(highlightTime)

        for highlightObject in objects:
            self.remove(highlightObject)

        fadeAnims.clear()
        for object in self.mobjects:
            fadeAnims.append(Restore(object))

        for highlightObject in objects:
            self.add(highlightObject)

        self.play(*fadeAnims, run_time=fadeTime)

class TemplateScene(NScene):
    def construct(self):

        ## Start

        ## Latest

        self.embed()

#########################################################################

skeletonPoints = [np.array([0, 3.5, 0]), # head
                  np.array([0, 2.35, 0]), # neck
                  np.array([0, 1.5, 0]), # spine_upper
                  np.array([-1.5, 1.5, 0]), #shoulder_L
                  np.array([1.5, 1.5, 0]), #shoulder_R
                  np.array([-2.5, 0, 0]), #elbow_L
                  np.array([2.5, 0, 0]), #elbow_R
                  np.array([-3, -1.5, 0]), #hand_L
                  np.array([3, -1.5, 0]), #hand_R
                  np.array([0, 0, 0]), #spine
                  np.array([-1, -1.5, 0]), #hip_L
                  np.array([1, -1.5, 0]), #hip_R
                  np.array([-1, -3.5, 0]), #knee_L
                  np.array([1, -3.5, 0]), #knee_R
                  np.array([-1, -5.5, 0]), #foot_L
                  np.array([1, -5.5, 0])] #foot_R

class AnimPose(NScene):
    def construct(self):
        poseText = Text("Pose", font=DefaultFont)
        poseBox = SurroundingRoundedRectangle(poseText, MED_SMALL_BUFF, WHITE)

        # Start

        self.play(AnimationGroup(ShowCreation(poseBox), ShowIncreasingSubsets(poseText), lag_ratio=0.25), run_time=1.5)

        # Pose Text
        transformsText = Text("Transforms", font=DefaultFont, font_size=20)
        transformsText.next_to(poseText, DOWN)
        transformsText.shift(UP * 0.25)

        textGroup = VGroup(poseText.copy(), transformsText.copy())
        targetShape = poseBox.getTargetShape(textGroup, MED_LARGE_BUFF)

        SeparatorLine = Line(poseText.get_corner(DL) + LEFT * 0.25, poseText.get_corner(DR) + RIGHT * 0.25)
        SeparatorLine.shift(UP * 0.15)

        self.play(AnimationGroup(
            AnimationGroup(poseBox.animate.set_shape(*targetShape), poseText.animate.shift(UP * 0.35)),
            AnimationGroup(ShowIncreasingSubsets(transformsText.shift(DOWN * 0.1)), ShowCreation(SeparatorLine)), lag_ratio=0.5), run_time=1)

        self.wait(1)

        # Transform Resize
        transformText = Text("Transform", font=DefaultFont, font_size=50)
        transformText.shift(UP * 0.5)

        transformDataText = Text("""
            Position
            Scale
            Rotation
            """, font=DefaultFont, font_size=30, line_spacing_height=1) #, alignment="LEFT")
        transformDataText.next_to(transformText, DOWN)

        transformTextGroup = VGroup(transformText, transformDataText)
        transformsBox = SurroundingRoundedRectangle(transformTextGroup, MED_LARGE_BUFF, WHITE)

        transformText.shift(UP * 0.15)
        transformDataText.shift(DOWN * 0.15)

        NewSeparatorLine = Line(transformText.get_corner(DL) + LEFT * 0.25, transformText.get_corner(DR) + RIGHT * 0.25)
        NewSeparatorLine.shift(DOWN * 0.25)

        poseFadeOutGroup = AnimationGroup(FadeOut(poseBox), FadeOut(poseText), run_time=0.35)
        transformHeaderGroup = AnimationGroup(ReplacementTransform(transformsText, transformText), ReplacementTransform(SeparatorLine, NewSeparatorLine), FadeIn(transformsBox), run_time=1)
        transformDataAnim = Write(transformDataText, run_time=1)

        timedAnims = [ poseFadeOutGroup, transformHeaderGroup, transformDataAnim ]

        timedAnimGroup = TimedAnimationGroup(timedAnims, [0, 0.1, 0.75], run_time=2)

        self.play(timedAnimGroup)

        self.wait(0.5)

        # Transform Circle

        transformCircle = Circle(radius=0.05, stroke_color=WHITE)

        removalTransformAnimGroup = AnimationGroup(Uncreate(NewSeparatorLine), Uncreate(transformDataText), Uncreate(transformText), run_time=0.25)

        self.play(AnimationGroup(removalTransformAnimGroup, ReplacementTransform(transformsBox, transformCircle), lag_ratio=0.65))

        shiftRatio = 0.35

        circleGroup = VGroup(transformCircle)

        poseCircleAnims = []
        for index, point in enumerate(skeletonPoints, start=0):
            newCircle = transformCircle.copy()
            if index == 0:
                poseCircleAnims.append(newCircle.animate.shift(point * shiftRatio).scale(4))
            else:
                poseCircleAnims.append(newCircle.animate.shift(point * shiftRatio))
            circleGroup.add(newCircle)

        skeletonText = Text("Skeleton Pose", font=DefaultFont, font_size=24)
        skeletonText.shift(DOWN * 7 * shiftRatio)

        self.play(AnimationGroup(AnimationGroup(*poseCircleAnims, lag_ratio=0.05), FadeIn(skeletonText, shift=RIGHT), lag_ratio=0.5))
        self.wait(0.75)
        self.play(FadeOut(skeletonText, shift=RIGHT))

        # PosePin

        posePinText = Text("PosePin", font=DefaultFont, font_size=16)
        posePinBox = SurroundingRoundedRectangle(posePinText, SMALL_BUFF, WHITE)
        posePinGroup = VGroup(posePinText, posePinBox)
        posePinGroup.shift(DOWN * 0.5)

        self.play(AnimationGroup(circleGroup.animate.scale(0.5).shift(UP * 1), FadeIn(posePinGroup, shift=LEFT, run_time=0.7), lag_ratio=0.3), run_time=1.5)

        arrowStart = posePinGroup.get_edge_center(LEFT)
        arrowEnd = arrowStart + (LEFT * 5)
        pinEvaluateArrow = CurvedArrow(arrowStart, arrowEnd, angle=TAU/10, stroke_color=GREY_B)
        pinEvaluateArrow.set_z_index(-0.5)

        self.play(ShowCreation(pinEvaluateArrow, run_time=1.5))

        self.wait(1.5)

        # Move Pose

        arrowEnd = pinEvaluateArrow.get_end()
        arrowEndPathShift = circleGroup.get_center() - posePinGroup.get_center()

        arrowMovePath = CurvedArrow(circleGroup.get_center(), arrowEnd + arrowEndPathShift, angle=TAU/10)

        circleGroup.set_z_index(-2)

        self.play(MoveAlongPath(circleGroup, arrowMovePath), run_time=2)
        self.play(circleGroup.animate.shift(-arrowEndPathShift + LEFT * 0.3 + DOWN * 0.075).scale(0).set_opacity(0))

        self.wait(1)

        # Latest

        self.embed()

class SetGraphVariable(NScene):
    def construct(self):

        ## Start

        graphRectStroke = 3
        variableRectStroke = 2

        graphBox = RoundedRectangle(width=2.5, height=3.25, corner_radius=0.2, stroke_width=graphRectStroke)
        graphText = Text("Graph", font=DefaultFont, font_size=16)
        graphText.align_to(graphBox, UP).shift(DOWN * 0.15)
        graphTextBox = VGroup(graphText, graphBox)

        self.play(ShowCreation(graphText), FadeIn(graphBox), lag_ratio=0.25)

        ## Mid

        boxArgs={"stroke_width": variableRectStroke}
        cornerRadius = 0.05

        variableTextBox1 = TextBoxGroup("Variable", fontSize=10, buffer=SMALL_BUFF, cornerRadius=cornerRadius, boxArgs=boxArgs)
        variableTextBox2 = TextBoxGroup("Variable", fontSize=10, buffer=SMALL_BUFF, cornerRadius=cornerRadius, boxArgs=boxArgs)
        variableTextBox3 = TextBoxGroup("Variable", fontSize=10, buffer=SMALL_BUFF, cornerRadius=cornerRadius, boxArgs=boxArgs)
        variableTextBox4 = TextBoxGroup("Variable", fontSize=10, buffer=SMALL_BUFF, cornerRadius=cornerRadius, boxArgs=boxArgs)
        variableTextBox5 = TextBoxGroup("Variable", fontSize=10, buffer=SMALL_BUFF, cornerRadius=cornerRadius, boxArgs=boxArgs)

        variableTextBoxes = [variableTextBox1, variableTextBox2, variableTextBox3, variableTextBox4, variableTextBox5]
        variablesGroup = VGroup(*variableTextBoxes)
        variablesGroup.align_to(graphBox, LEFT).arrange(DOWN, buff=0.15, aligned_edge=LEFT).shift(DOWN * 0.1 + LEFT * 0.5)

        valueTextBox = TextBoxGroup("Value", fontSize=12, buffer=SMALL_BUFF, cornerRadius=cornerRadius, boxArgs=boxArgs)
        valueTextBox.shift(RIGHT * 2.5)

        valueSetArrow = NCurvedArrow(valueTextBox.get_edge_center(LEFT) + LEFT * 0.1, variableTextBox3.get_edge_center(RIGHT) + RIGHT * 0.1, tipWidth=DEFAULT_ARROW_TIP_WIDTH/2, tipLength=DEFAULT_ARROW_TIP_LENGTH/2, angle=TAU/8)

        self.play(AnimationGroup(*(var.ShowCreation() for var in variableTextBoxes), valueTextBox.ShowCreation(), ShowCreation(valueSetArrow), lag_ratio=0.2), run_time=1.5)

        self.HighlightObjects(valueSetArrow, variableTextBox3, valueTextBox, fade=0.35)

        self.wait(1)

        ## Latest

        self.embed()

class StateMachineNodeAndGraph(NScene):
    def construct(self):

        # Start

        shiftDistance = 2
        nodeShift = LEFT * shiftDistance

        textLineExtraDist = 0.65
        textLineDownShift = 0.2

        stateMachineNode = TextBoxGroup("StateMachine Node", fontSize=16)

        graphBox = RoundedRectangle(width=3.5, height=4.5, corner_radius=0.2)
        graphText = Text("State Graph", font=DefaultFont, font_size=20)
        graphText.align_to(graphBox, UP).shift(DOWN * 0.25)
        graphTextLine = Line(graphText.get_corner(DL) + LEFT * textLineExtraDist + DOWN * textLineDownShift, graphText.get_corner(DR) + RIGHT * textLineExtraDist + DOWN * textLineDownShift)
        graphTextLine.fade(0.35)
        graphTextBox = VGroup(graphText, graphBox, graphTextLine)
        graphTextBox.shift(RIGHT * shiftDistance)

        dashShiftDistance = 0.15

        topLine = DashedLine(stateMachineNode.get_corner(UR) + nodeShift, graphTextBox.get_corner(UL) + DOWN * dashShiftDistance, dash_length=0.1)
        bottomLine = DashedLine(stateMachineNode.get_corner(DR) + nodeShift, graphTextBox.get_corner(DL) + UP * dashShiftDistance, dash_length=0.1)

        topLine.fade(0.35)
        bottomLine.fade(0.35)

        self.play(stateMachineNode.ShowCreation())

        # ShiftNode

        self.play(AnimationGroup(AnimationGroup(stateMachineNode.animate.shift(nodeShift), FadeIn(graphBox), ShowCreation(graphText), ShowCreation(graphTextLine), run_time=1.25, lag_ratio=0.25), AnimationGroup(ShowCreation(topLine), ShowCreation(bottomLine)), lag_ratio=0.5))

        # State Nodes

        stateNames = ["Idle", "Run", "Jump"]

        states = [TextBoxGroup(stateNames[i], buffer=SMALL_BUFF, cornerRadius=0.5, boxArgs={"stroke_width": 2.5}) for i in range(3)]

        stateGraphContentCenter = graphTextBox.get_center() - (graphTextBox.get_edge_center(UP) - graphTextLine.get_edge_center(DOWN)) / 2

        for state in states:
            state.move_to(stateGraphContentCenter)

        states[0].shift(UP + LEFT * 0.35)
        states[1].shift(DOWN * 1 + LEFT * 0.85)
        states[2].shift(DOWN * 0.25 + RIGHT * 1)

        self.play(*[state.ShowCreation() for state in states], run_time=0.5)

        # Arrow

        stateArrowOffset = 0.1
        arrowStrokeWidth = 2.5

        idleRunArrow = NCurvedDoubleArrow(states[0].get_edge_center(DOWN) + DOWN * stateArrowOffset, states[1].get_edge_center(UP) + UP * stateArrowOffset, angle=0, stroke_width=arrowStrokeWidth)
        runJumpArrow = NCurvedArrow(states[1].get_edge_center(RIGHT) + RIGHT * stateArrowOffset, states[2].get_edge_center(LEFT) + LEFT * stateArrowOffset, angle=0, stroke_width=arrowStrokeWidth)
        jumpIdleArrow = NCurvedDoubleArrow(states[2].get_edge_center(UP) + UP * stateArrowOffset * 0.25 + LEFT * 0.275, states[0].get_edge_center(RIGHT) + RIGHT * stateArrowOffset * 0.5 + DOWN * 0.2, angle=0, stroke_width=arrowStrokeWidth)

        self.play(AnimationGroup(idleRunArrow.ShowCreation(), ShowCreation(runJumpArrow), jumpIdleArrow.ShowCreation(), lag_ratio=0.1), run_time=1)

        # Shift StateGraph & StateMachineNode

        stateGraphGroup = VGroup(graphTextBox, *states, idleRunArrow, runJumpArrow, jumpIdleArrow)
        stateMachineNodeGroup =  VGroup(stateMachineNode, topLine, bottomLine)

        self.play(stateGraphGroup.animate.shift(LEFT * 5), stateMachineNodeGroup.animate.shift(LEFT * 5).fade(1))
        self.remove(stateMachineNodeGroup)

        runJumpArrowTangent = rotate_vector(normalize(runJumpArrow.get_end() - runJumpArrow.get_start()), -np.pi/2)
        ruleNodePos = runJumpArrow.get_center() + runJumpArrowTangent * 0.25

        ruleRotation = np.pi*0.165

        ruleEllipse = Ellipse(width=0.45, height=0.3, stroke_color=WHITE, color=WHITE, stroke_width=2.5)
        ruleText = Text("Rule", font=DefaultFont, font_size=12, stroke_color=WHITE)
        rule = VGroup(ruleText, ruleEllipse)
        rule.shift(ruleNodePos)
        rule.rotate(ruleRotation)

        self.play(ShowCreation(ruleEllipse), ShowCreation(ruleText), run_time=0.5)

        self.wait(0.5)

        # Zoom Into Rule

        newRuleBox = RoundedRectangle(width=1.65, height=0.4, stroke_color=WHITE, color=WHITE, stroke_width=2, corner_radius=0.1)
        newRuleText = Text("(Run -> Jump) Rule", font=DefaultFont, font_size=12, stroke_color=WHITE)
        newRule = VGroup(newRuleText, newRuleBox)
        newRule.shift(LEFT * 2.5).scale(1.75)

        dashShiftDistance = 0.05
        textLineExtraDist = 0.2
        textLineDownShift = 0.1

        self.play(stateGraphGroup.animate.fade(1), Transform(rule, newRule))

        # RuleGraph

        ruleGraphBox = RoundedRectangle(width=2.5, height=1.5, corner_radius=0.2)
        ruleGraphText = Text("Rule Graph", font=DefaultFont, font_size=20)
        ruleGraphText.align_to(ruleGraphBox, UP).shift(DOWN * 0.25)
        ruleGraphTextLine = Line(ruleGraphText.get_corner(DL) + LEFT * textLineExtraDist + DOWN * textLineDownShift, ruleGraphText.get_corner(DR) + RIGHT * textLineExtraDist + DOWN * textLineDownShift)
        ruleGraphTextLine.fade(0.35)
        ruleGraphTextBox = VGroup(ruleGraphText, ruleGraphBox, ruleGraphTextLine)
        ruleGraphTextBox.shift(RIGHT * shiftDistance)

        ruleTopLine = DashedLine(rule.get_corner(UR), ruleGraphBox.get_corner(UL) + DOWN * dashShiftDistance, dash_length=0.1)
        ruleBottomLine = DashedLine(rule.get_corner(DR), ruleGraphBox.get_corner(DL) + UP * dashShiftDistance, dash_length=0.1)
        ruleTopLine.fade(0.35)
        ruleBottomLine.fade(0.35)

        self.play(AnimationGroup(AnimationGroup(ShowCreation(ruleTopLine), ShowCreation(ruleBottomLine)), AnimationGroup(FadeIn(ruleGraphBox), ShowCreation(ruleGraphText), ShowCreation(ruleGraphTextLine), lag_ratio=0.1)), run_time=0.75)

        # Rule Text

        ruleGraphContentCenter = ruleGraphBox.get_center() - (ruleGraphBox.get_edge_center(UP) - ruleGraphTextLine.get_edge_center(DOWN)) / 2

        ruleText = Text("return isJumping;", font=DefaultFont, font_size=16, fill_color=GREY_C)
        ruleText.shift(ruleGraphContentCenter)

        self.play(ShowCreation(ruleText), run_time=0.5)

        self.wait(0.5)

        # Latest

        self.embed()

class StateTransition(NScene):
    def construct(self):

        # Start

        state1 = TextBoxGroup("State1", buffer=MED_SMALL_BUFF, fontSize=24, cornerRadius=0.35, boxArgs={"stroke_width": 2.5})
        state2 = TextBoxGroup("State2", buffer=MED_SMALL_BUFF, fontSize=24, cornerRadius=0.5, boxArgs={"stroke_width": 2.5})
        state2.next_to(state1, RIGHT)

        statesGroup = VGroup(state1, state2)
        statesGroup.center()
        statesGroup.arrange(RIGHT, buff=3.5)

        self.play(FadeIn(state1, shift=DOWN * 2.5), FadeIn(state2, shift=DOWN * 2.5), run_time=2)

        line = DashedLine(state1.get_edge_center(RIGHT) + RIGHT * 0.175, state2.get_edge_center(LEFT) + LEFT * 0.1, dash_length=0.125)
        line.add_tip(width=DEFAULT_ARROW_TIP_WIDTH/2, length=DEFAULT_ARROW_TIP_LENGTH/2)

        crossLineHalfDist = 0.5
        crossLineHorRatio = 1.25
        crossLineVertHalfDist = crossLineHalfDist / 2
        crossLineHorHalfDist = crossLineVertHalfDist * crossLineHorRatio
        lineCenter = line.get_center()
        crossLine1 = Line(lineCenter + (UP * crossLineVertHalfDist + LEFT * crossLineHorHalfDist), lineCenter + (DOWN * crossLineVertHalfDist + RIGHT * crossLineHorHalfDist), stroke_color=WHITE)
        crossLine2 = Line(lineCenter + (UP * crossLineVertHalfDist + RIGHT * crossLineHorHalfDist), lineCenter + (DOWN * crossLineVertHalfDist + LEFT * crossLineHorHalfDist), stroke_color=WHITE)
        lineCross = VGroup(crossLine1, crossLine2)
        lineGroup = VGroup(line, lineCross)

        line.fade(0.3)
        lineCross.fade(0.15)

        # Flash Arrow

        self.play(AnimationGroup(FadeIn(line), FadeIn(lineCross), lag_ratio=0.5), run_time=1)

        self.wait(1)

        # Mid

        self.play(FadeOut(lineGroup), run_time=0.5)

        self.wait(1)

        # Transition

        transitionEllipse = RoundedRectangle(width=1.25, height=0.7, stroke_color=WHITE, color=WHITE, stroke_width=2.5, corner_radius=0.35)
        transitionText = Text("Transition", font_size=20, fill_color=WHITE)
        transition = VGroup(transitionEllipse, transitionText)
        transition.shift(statesGroup.get_center())
        transition.fade(0.15)

        inTransLine = Line((state1.get_edge_center(RIGHT) + LEFT * 0.5) + RIGHT * 0.175, transition.get_edge_center(LEFT) + LEFT * 0.1)
        inTransLine.add_tip(width=DEFAULT_ARROW_TIP_WIDTH/2, length=DEFAULT_ARROW_TIP_LENGTH/2)
        inTransLine.fade(0.15)

        outTransLine = Line(transition.get_edge_center(RIGHT) + RIGHT * 0.175, (state2.get_edge_center(LEFT) + RIGHT * 0.5) + LEFT * 0.1)
        outTransLine.add_tip(width=DEFAULT_ARROW_TIP_WIDTH/2, length=DEFAULT_ARROW_TIP_LENGTH/2)
        outTransLine.fade(0.15)

        self.play(AnimationGroup(
            AnimationGroup(FadeIn(transition, DOWN), state1.animate.shift(LEFT * 0.5), state2.animate.shift(RIGHT * 0.5)),
            ShowCreation(inTransLine), ShowCreation(outTransLine), lag_ratio=0.5))

        self.wait(0.5)

        allObjects = VGroup(statesGroup, transition, inTransLine, outTransLine)

        self.play(allObjects.animate.shift(DOWN))

        self.wait(1)

        self.play(FadeOut(allObjects, shift=DOWN))

        # Latest

        self.embed()

class SkeletonSize(NScene):
    def construct(self):

        # Start

        float4Texts = [TextBoxGroup("float4", fontSize=24, buffer=0.125, cornerRadius=0.5) for i in range(3)]

        VGroup(*float4Texts).arrange(RIGHT, buff=1)

        self.play(*[float4Text.ShowCreation() for float4Text in float4Texts], run_time=0.75)
        self.wait(0.5)

        # Pos, Rot & Scale Transform

        dataTexts = [TextBoxGroup("Position", fontSize=24, buffer=0.125, cornerRadius=0.5),
                     TextBoxGroup("Rotation", fontSize=24, buffer=0.125, cornerRadius=0.5),
                     TextBoxGroup("Scale", fontSize=24, buffer=0.125, cornerRadius=0.5)]

        for float4Text, dataText in zip(float4Texts, dataTexts):
            dataText.move_to(float4Text.get_center())

        bytesTexts = VGroup()
        bytesAnims = []
        for dataText in dataTexts:
            bytesText = Text("12 bytes", font_size=18)
            bytesText.next_to(dataText, UP)
            bytesTexts.add(bytesText)
            bytesAnims.append(ShowCreation(bytesText))

        self.play(ReplacementTransform(float4Texts[0], dataTexts[0]), bytesAnims[0], run_time=0.5)
        self.play(ReplacementTransform(float4Texts[1], dataTexts[1]), bytesAnims[1], run_time=0.5)
        self.play(ReplacementTransform(float4Texts[2], dataTexts[2]), bytesAnims[2], run_time=0.5)

        # Bytes Text        

        totalBytes = Text("48 bytes", font_size=20)
        totalBytes.next_to(bytesTexts[1], UP).shift(DOWN * 0.35)

        dataTextsGroup = VGroup(*dataTexts)
        dataTextsRectangle = SurroundingRoundedRectangle(dataTextsGroup, buff=MED_SMALL_BUFF, corner_radius=0.1)

        self.play(AnimationGroup(ReplacementTransform(bytesTexts, totalBytes)), FadeIn(dataTextsRectangle, run_time=1), lag_ratio=0.25)

        totalMathEquationText = Text("48 bytes x 100 = ~5 KB", font_size=32)
        times100Text = totalMathEquationText.copy()
        for charIndex in range(7):
            times100Text.remove(times100Text[0])
        for charIndex in range(5):
            times100Text.remove(times100Text[4])

        equals100KBText = totalMathEquationText.copy()
        for charIndex in range(11):
            equals100KBText.remove(equals100KBText[0])

        biggerBytesText = Text("48 bytes", font_size=32)

        biggerBytesText.align_to(totalMathEquationText, LEFT)

        # Pre Equation

        self.play(FadeOut(dataTextsRectangle), FadeOut(dataTextsGroup), ReplacementTransform(totalBytes, biggerBytesText))
        self.wait(0.5)
        self.play(ShowCreation(times100Text), run_time=0.5)
        self.wait(0.5)
        self.play(ShowCreation(equals100KBText), run_time=0.5)
        self.wait(0.5)

        self.add(totalMathEquationText)
        self.remove(biggerBytesText, times100Text, equals100KBText)

        # Pose Anim

        transformCircle = Circle(radius=0.05, stroke_color=WHITE)
        transformCircle.shift(UP * 0.5)
        circleGroup = VGroup(transformCircle)

        shiftRatio = 0.25

        poseCircleAnims = []
        for index, point in enumerate(skeletonPoints, start=0):
            newCircle = transformCircle.copy()
            if index == 0:
                poseCircleAnims.append(newCircle.animate.shift(point * shiftRatio).scale(4))
            else:
                poseCircleAnims.append(newCircle.animate.shift(point * shiftRatio))
            circleGroup.add(newCircle)

        self.play(totalMathEquationText.animate.shift(DOWN * 1.5), ShowCreation(transformCircle), AnimationGroup(*poseCircleAnims, lag_ratio=0.025, run_time=0.75))

        # Text Removal

        textRemovalAnims = []
        for i in range(13):
            textRemovalAnims.append(Uncreate(totalMathEquationText[12 - i]))
        textRemovalAnims.append(VGroup(*[totalMathEquationText[13 + i] for i in range(3)]).animate.next_to(circleGroup, DOWN).shift(DOWN * 0.15))

        self.play(*textRemovalAnims, lag_ratio=0.1)

        poseKBText = totalMathEquationText
        del totalMathEquationText

        self.wait(1)

        textLineExtraDist = 1
        textLineDownShift = 0.2

        statePositions = [
            (-1.32, -1.88),
            ( 0.02, -1.61),
            ( 1.18, -1.92),
            (-1.47, -0.12),
            (-0.18, -0.48),
            ( 1.36, -0.22),
            (-1.08,  0.96),
            ( 0.55,  1.52),
            ( 1.22,  0.74),
            (-0.63,  1.93)]

        graphBox = RoundedRectangle(width=3.5, height=4.5, corner_radius=0.2)
        graphText = Text("Graph", font=DefaultFont, font_size=20)
        graphText.align_to(graphBox, UP).shift(DOWN * 0.25)
        graphTextLine = Line(graphText.get_corner(DL) + LEFT * textLineExtraDist + DOWN * textLineDownShift, graphText.get_corner(DR) + RIGHT * textLineExtraDist + DOWN * textLineDownShift, stroke_width=3)
        graphTextLine.fade(0.35)
        graphTextBox = VGroup(graphText, graphBox, graphTextLine)
        graphTextBox.shift(LEFT * 2)

        states = [RoundedRectangle(width=0.5, height=0.35, corner_radius=0.05, stroke_width=3) for statePos in statePositions]

        stateGraphContentCenter = graphTextBox.get_center() - (graphTextBox.get_edge_center(UP) - graphTextLine.get_edge_center(DOWN)) / 2

        for state, statePos in zip(states, statePositions):
            state.move_to(stateGraphContentCenter + ((statePos[0] * RIGHT) + (statePos[1] * DOWN)) * 0.75)

        fullGraph = VGroup(graphTextBox, *states)

        # Pose Shift

        self.play(circleGroup.animate.shift(RIGHT * 2 + DOWN * 0.25), poseKBText.animate.shift(RIGHT * 2+ DOWN * 0.25).fade(1), FadeIn(graphTextBox, shift=RIGHT * 2), *[FadeIn(state, shift=RIGHT * 2) for state in states])
        self.remove(poseKBText)

        memoryRectBuff = MED_LARGE_BUFF
        memoryRect = RoundedRectangle(width=graphTextBox.get_width() + memoryRectBuff, height=graphTextBox.get_height() + memoryRectBuff, corner_radius=0.2)
        memoryText = graphText = Text("Memory", font=DefaultFont, font_size=20)
        memoryRect.move_to(graphTextBox)
        memoryText.next_to(memoryRect, UP)

        # Memory

        self.play(fullGraph.animate.scale(0.85), FadeIn(memoryRect), FadeIn(memoryText), lag_ratio=0.15)

        self.wait(0.5)

        extraWidth = circleGroup.get_edge_center(RIGHT)[0] - fullGraph.get_edge_center(RIGHT)[0]

        newMemoryRect = RoundedRectangle(width=memoryRect.get_width() + extraWidth, height=memoryRect.get_height(), corner_radius=0.2)
        newMemoryRect.align_to(memoryRect, LEFT)

        self.play(ReplacementTransform(memoryRect, newMemoryRect), memoryText.animate.next_to(newMemoryRect, UP))

        memoryRect = newMemoryRect
        del newMemoryRect

        memoryGroup = VGroup(fullGraph, memoryRect, memoryText, circleGroup)

        newPose1 = circleGroup.copy().shift(RIGHT * circleGroup.get_width() * 0.7)
        newPose2 = newPose1.copy().shift(RIGHT * circleGroup.get_width() * 1.25)

        # Pre Shift

        self.play(memoryGroup.animate.shift(LEFT * 1.5), FadeIn(newPose1, shift=LEFT * 1.5), FadeIn(newPose2, shift=LEFT * 1.5))
        self.wait(0.5)
        self.play(circleGroup.animate.shift(LEFT * 1.5), newPose1.animate.shift(LEFT * 2.25), newPose2.animate.shift(LEFT * 2.25))
        self.wait(0.5)

        shiftDistance = -newPose1.get_center()[0]
        memoryRectShift = -memoryRect.get_center()

        poses = [circleGroup, newPose1, newPose2]

        self.play(FadeOut(fullGraph, shift=RIGHT * shiftDistance), *[pose.animate.shift(RIGHT * shiftDistance) for pose in poses], memoryRect.animate.shift(memoryRectShift), memoryText.animate.shift(memoryRectShift))
        self.wait(1.5)
        
        everything = VGroup(*poses, memoryText, memoryRect)

        # Fade Out

        self.play(everything.animate.set_opacity(0), lag_ratio=0.1, run_time=2.5)
        self.remove(everything)

        # Latest

        self.embed()

class SimpleInstructionEval(NScene):
    def construct(self):

        ## Start

        frameWidth = self.camera.get_frame_width()

        sizeMul = 1.3

        instructionsText = Text("Instructions", font_size=20 * 1.2, font=DefaultFont)
        instructionsText.shift(UP * 0.75)

        self.play(FadeIn(instructionsText))

        ## Push Pose

        instructionFontSize = 16 * sizeMul
        clipDataFontSize = 11 * sizeMul

        instructionRectWidth = 2.25 * sizeMul
        instructionRectHeight = 0.45 * sizeMul
        instructionRectStroke = 2.25 * sizeMul

        instructionSpacing = 0.5 * sizeMul

        instructionRect = RoundedRectangle(instructionRectWidth, instructionRectHeight, corner_radius=0.1, stroke_width=instructionRectStroke)
        pushPoseText = Text("Push Pose", font=DefaultFont, font_size=instructionFontSize)
        pushPoseInstruction = VGroup(pushPoseText, instructionRect)

        pushPoseInstruction.next_to(instructionsText, DOWN)

        self.play(FadeIn(pushPoseInstruction, shift=UP * instructionSpacing))
        self.wait(0.5)

        ## Anim Clip

        animClipRect = RoundedRectangle(instructionRectWidth, instructionRectHeight, corner_radius=0.1, stroke_width=instructionRectStroke)
        animClipText = Text("Animation Clip", font=DefaultFont, font_size=instructionFontSize)
        animClipInstruction = VGroup(animClipText, animClipRect)

        animClipInstruction.next_to(pushPoseInstruction, DOWN)

        self.play(FadeIn(animClipInstruction, shift=UP * instructionSpacing))
        self.wait(0.5)

        ## Anim Clip Data

        animClipDataRect = RoundedRectangle(instructionRectWidth, 1.15 * (1 + (sizeMul - 1) / 2), corner_radius=0.1, stroke_width=instructionRectStroke)
        animClipDataRect.align_to(animClipRect, UL)

        clipDataText1 = Text("Pose Weight", font=DefaultFont, font_size=clipDataFontSize, fill_color=GREY_C)
        clipDataText2 = Text("Clip Index", font=DefaultFont, font_size=clipDataFontSize, fill_color=GREY_C)
        clipDataText3 = Text("Eval Time", font=DefaultFont, font_size=clipDataFontSize, fill_color=GREY_C)

        clipDataTextGroup = VGroup(clipDataText1, clipDataText2, clipDataText3).arrange(DOWN, buff=0.1)
        clipDataText2.align_to(clipDataText1, LEFT)
        clipDataText3.align_to(clipDataText1, LEFT)

        clipDataTextGroup.next_to(animClipText, DOWN * 0.4).align_to(animClipText, LEFT)

        ogAnimClipRect = animClipRect.copy()

        self.play(AnimationGroup(Transform(animClipRect, animClipDataRect), AnimationGroup(*[ShowCreation(subObject) for subObject in clipDataTextGroup.submobjects], lag_ratio=0.1), lag_ratio=0.35))
        self.wait(0.5)

        ## Shrink

        self.play(AnimationGroup(AnimationGroup(*[Uncreate(subObject, run_time=0.5) for subObject in reversed(clipDataTextGroup.submobjects)], lag_ratio=0.5), Transform(animClipRect, ogAnimClipRect), lag_ratio=0.35))
        self.wait(0.5)

        ## Latest

        self.embed()

class ComplexInstructionEval(NScene):
    def construct(self):

        ## Start

        frameWidth = self.camera.get_frame_width()

        sizeMul = 1.3

        instructionsText = Text("Instructions", font_size=20 * 1.2, font=DefaultFont)
        instructionsText.shift(UP * 2)

        self.play(FadeIn(instructionsText))

        ## Push Pose

        instructionFontSize = 16 * sizeMul
        clipDataFontSize = 11 * sizeMul

        instructionRectWidth = 2.25 * sizeMul
        instructionRectHeight = 0.45 * sizeMul
        instructionRectStroke = 2.25 * sizeMul

        instructionSpacing = 0.5 * sizeMul

        instructionRect = RoundedRectangle(instructionRectWidth, instructionRectHeight, corner_radius=0.1, stroke_width=instructionRectStroke)
        pushPoseText = Text("Push Pose", font=DefaultFont, font_size=instructionFontSize)
        pushPoseInstruction = VGroup(pushPoseText, instructionRect)

        pushPoseInstruction.next_to(instructionsText, DOWN)

        self.play(FadeIn(pushPoseInstruction, shift=UP * instructionSpacing))
        self.wait(0.5)

        ## Anim Clip

        animClipRect = instructionRect.copy().center()
        animClipText = Text("Animation Clip (A)", font=DefaultFont, font_size=instructionFontSize)
        animClipInstruction = VGroup(animClipText, animClipRect)

        animClipInstruction.next_to(pushPoseInstruction, DOWN)

        self.play(FadeIn(animClipInstruction, shift=UP * instructionSpacing))
        self.wait(0.5)

        ## Blend Input A

        blendInputGroupBuffer = 0.15
        blendInputAShiftDistance = (blendInputGroupBuffer / 2)
        blendInputAShift = DOWN * blendInputAShiftDistance
        blendInputAInstructionGroup = VGroup(pushPoseInstruction, animClipInstruction)

        blendInputARect = SurroundingRoundedRectangle(blendInputAInstructionGroup, blendInputGroupBuffer, corner_radius=0.1, color=GREY_C)
        blendInputARect.shift(blendInputAShift)

        blendInputAText = Text("Blend Input (A)", font=DefaultFont, font_size=14, fill_color=GREY_C)
        blendInputAText.next_to(blendInputARect, RIGHT)

        blendInputAGroup = VGroup(blendInputAInstructionGroup, blendInputARect)

        self.play(FadeIn(blendInputARect, shift=blendInputAShift), blendInputAInstructionGroup.animate.shift(blendInputAShift), FadeIn(blendInputAText, shift=blendInputAShift))

        ## 2nd Push

        pushPoseRect2 = instructionRect.copy().center()
        pushPoseText2 = Text("Push Pose", font=DefaultFont, font_size=instructionFontSize)
        pushPoseInstruction2 = VGroup(pushPoseText2, pushPoseRect2)

        pushPoseInstruction2.next_to(animClipInstruction, DOWN * 1.25)

        self.play(FadeIn(pushPoseInstruction2, shift=UP * instructionSpacing))
        self.wait(0.5)

        ## 2nd Anim Clip

        animClipRect2 = instructionRect.copy().center()
        animClipText2 = Text("Animation Clip (B)", font=DefaultFont, font_size=instructionFontSize)
        animClipInstruction2 = VGroup(animClipText2, animClipRect2)

        animClipInstruction2.next_to(pushPoseInstruction2, DOWN)

        self.play(FadeIn(animClipInstruction2, shift=UP * instructionSpacing))
        self.wait(0.5)

        ## Blend Input B

        blendInputBShiftDistance = (blendInputGroupBuffer / 3) * 2
        blendInputBShift = DOWN * blendInputBShiftDistance
        blendInputBInstructionGroup = VGroup(pushPoseInstruction2, animClipInstruction2)

        blendInputBRect = SurroundingRoundedRectangle(blendInputBInstructionGroup, blendInputGroupBuffer, corner_radius=0.1, color=GREY_C)
        blendInputBRect.shift(blendInputBShift)

        blendInputBText = Text("Blend Input (B)", font=DefaultFont, font_size=14, fill_color=GREY_C)
        blendInputBText.next_to(blendInputBRect, RIGHT)

        self.play(FadeIn(blendInputBRect, shift=blendInputBShift), blendInputBInstructionGroup.animate.shift(blendInputBShift), FadeIn(blendInputBText, shift=blendInputAShift))
        self.wait(0.5)

        blendInputBGroup = VGroup(blendInputBInstructionGroup, blendInputBRect)

        ## Blend Instr

        blendInstrRect = instructionRect.copy().center()
        blendInstrText = Text("Blend-2", font=DefaultFont, font_size=instructionFontSize)
        blendInstruction = VGroup(blendInstrText, blendInstrRect)

        blendInstruction.next_to(animClipInstruction2, DOWN * 1.25)

        self.play(FadeIn(blendInstruction, shift=UP * instructionSpacing))
        self.wait(0.5)

        ## Blend Group

        blendGroup = VGroup(blendInputAGroup, blendInputBGroup, blendInstruction)

        blendGroupShiftDistance = (blendInputGroupBuffer / 3) * 2
        blendGroupShift = DOWN * blendGroupShiftDistance
        blendRectGroup = VGroup(blendInputARect, blendInputBRect, blendInstruction)

        blendGroupRect = SurroundingRoundedRectangle(blendRectGroup, blendInputGroupBuffer, corner_radius=0.1, color=GREY_C)
        blendGroupRect.shift(blendGroupShift)

        blendGroupText = Text("Blend", font=DefaultFont, font_size=14, fill_color=GREY_C)
        blendGroupText.next_to(blendGroupRect, LEFT)

        self.play(blendGroup.animate.shift(blendGroupShift),
            FadeIn(blendGroupRect, shift=blendGroupShift), FadeIn(blendGroupText, shift=blendGroupShift),
            VGroup(blendInputAText, blendInputBText).animate.shift(blendGroupShift + (RIGHT * blendGroupShiftDistance)), lag_ratio=0.005)
        self.wait(0.5)

        ## Latest

        self.embed()

class SimpleInstructionPoseEval(NScene):
    def construct(self):

        ## Start

        sizeMul = 1.3

        instructionsText = Text("Instructions", font_size=20 * 1.2, font=DefaultFont)
        instructionsText.shift(UP * 0.75)

        ## Push Pose

        instructionFontSize = 16 * sizeMul
        clipDataFontSize = 11 * sizeMul

        instructionRectWidth = 2.25 * sizeMul
        instructionRectHeight = 0.45 * sizeMul
        instructionRectStroke = 2.25 * sizeMul

        instructionSpacing = 0.5 * sizeMul

        instructionRect = RoundedRectangle(instructionRectWidth, instructionRectHeight, corner_radius=0.1, stroke_width=instructionRectStroke)
        pushPoseText = Text("Push Pose", font=DefaultFont, font_size=instructionFontSize)
        pushPoseInstruction = VGroup(pushPoseText, instructionRect)

        pushPoseInstruction.next_to(instructionsText, DOWN)
    
        animClipRect = RoundedRectangle(instructionRectWidth, instructionRectHeight, corner_radius=0.1, stroke_width=instructionRectStroke)
        animClipText = Text("Animation Clip", font=DefaultFont, font_size=instructionFontSize)
        animClipInstruction = VGroup(animClipText, animClipRect)

        animClipInstruction.next_to(pushPoseInstruction, DOWN)

        self.add(instructionsText, animClipInstruction, pushPoseInstruction)

        self.wait(0.5)

        self.HighlightObjects(pushPoseInstruction, fade=0.5)

        self.wait(0.5)

        self.HighlightObjects(animClipInstruction, fade=0.5)

        self.wait(0.5)

        ## Latest

        self.embed()

class ComplexInstructionPoseEval(NScene):
    def construct(self):

        ## Start

        sizeMul = 1.3

        instructionsText = Text("Instructions", font_size=20 * 1.2, font=DefaultFont)
        instructionsText.shift(UP * 2)

        self.play(FadeIn(instructionsText))

        ## Push Pose

        instructionFontSize = 16 * sizeMul
        clipDataFontSize = 11 * sizeMul

        instructionRectWidth = 2.25 * sizeMul
        instructionRectHeight = 0.45 * sizeMul
        instructionRectStroke = 2.25 * sizeMul

        instructionSpacing = 0.5 * sizeMul

        instructionRect = RoundedRectangle(instructionRectWidth, instructionRectHeight, corner_radius=0.1, stroke_width=instructionRectStroke)
        pushPoseText = Text("Push Pose", font=DefaultFont, font_size=instructionFontSize)
        pushPoseInstruction = VGroup(pushPoseText, instructionRect)

        pushPoseInstruction.next_to(instructionsText, DOWN)

        ## Anim Clip

        animClipRect = instructionRect.copy().center()
        animClipText = Text("Animation Clip (A)", font=DefaultFont, font_size=instructionFontSize)
        animClipInstruction = VGroup(animClipText, animClipRect)

        animClipInstruction.next_to(pushPoseInstruction, DOWN)

        ## Blend Input A

        blendInputGroupBuffer = 0.15
        blendInputAShiftDistance = (blendInputGroupBuffer / 2)
        blendInputAShift = DOWN * blendInputAShiftDistance
        blendInputAInstructionGroup = VGroup(pushPoseInstruction, animClipInstruction)

        blendInputARect = SurroundingRoundedRectangle(blendInputAInstructionGroup, blendInputGroupBuffer, corner_radius=0.1, color=GREY_C)
        blendInputARect.shift(blendInputAShift)

        blendInputAGroup = VGroup(blendInputAInstructionGroup, blendInputARect)

        ## 2nd Push

        pushPoseRect2 = instructionRect.copy().center()
        pushPoseText2 = Text("Push Pose", font=DefaultFont, font_size=instructionFontSize)
        pushPoseInstruction2 = VGroup(pushPoseText2, pushPoseRect2)

        pushPoseInstruction2.next_to(animClipInstruction, DOWN)

        ## 2nd Anim Clip

        animClipRect2 = instructionRect.copy().center()
        animClipText2 = Text("Animation Clip (B)", font=DefaultFont, font_size=instructionFontSize)
        animClipInstruction2 = VGroup(animClipText2, animClipRect2)

        animClipInstruction2.next_to(pushPoseInstruction2, DOWN)

        ## Blend Input B

        blendInputBShiftDistance = (blendInputGroupBuffer / 3) * 2
        blendInputBShift = DOWN * blendInputBShiftDistance
        blendInputBInstructionGroup = VGroup(pushPoseInstruction2, animClipInstruction2)

        blendInputBRect = SurroundingRoundedRectangle(blendInputBInstructionGroup, blendInputGroupBuffer, corner_radius=0.1, color=GREY_C)
        blendInputBRect.shift(blendInputBShift + DOWN * 0.25 / 2)

        blendInputBText = Text("Blend Input (B)", font=DefaultFont, font_size=14, fill_color=GREY_C)
        blendInputBText.next_to(blendInputBRect, RIGHT)

        blendInputBGroup = VGroup(blendInputBInstructionGroup, blendInputBRect)

        ## Blend Instr

        blendInstrRect = instructionRect.copy().center()
        blendInstrText = Text("Blend-2", font=DefaultFont, font_size=instructionFontSize)
        blendInstruction = VGroup(blendInstrText, blendInstrRect)

        blendInstruction.next_to(animClipInstruction2, DOWN)

        ## Add instructions

        self.add(instructionsText, pushPoseInstruction, animClipInstruction,
                 pushPoseInstruction2, animClipInstruction2, blendInstruction)

        self.wait(0.5)

        ## Add Blend Rects

        self.play(FadeIn(VGroup(blendInputARect, blendInputBRect)),
            blendInputAInstructionGroup.animate.shift(blendInputAShift),
            blendInputBInstructionGroup.animate.shift(blendInputBShift + DOWN * 0.25 / 2),
            blendInstruction.animate.shift(DOWN * 0.25))
        self.wait(0.5)

        ## Highlight

        self.HighlightObjects(blendInputAGroup, fade=0.5)

        self.wait(0.5)

        self.HighlightObjects(blendInputBGroup, fade=0.5)

        self.wait(0.5)

        self.HighlightObjects(blendInstruction, fade=0.5)

        self.wait(0.5)

        ## Latest

        self.embed()

class AdditionalBlendEval(NScene):
    def construct(self):

        ## Start

        sizeMul = 1

        instructionsText = Text("Instructions", font_size=20 * 1.2, font=DefaultFont)
        instructionsText.shift(UP * 3)

        ## Push Pose

        instructionFontSize = 16 * sizeMul
        clipDataFontSize = 11 * sizeMul

        instructionRectWidth = 2.25 * sizeMul
        instructionRectHeight = 0.45 * sizeMul
        instructionRectStroke = 2.25 * sizeMul

        instructionSpacing = 0.125 * sizeMul

        instructionRect = RoundedRectangle(instructionRectWidth, instructionRectHeight, corner_radius=0.1, stroke_width=instructionRectStroke)
        pushPoseText = Text("Push Pose", font=DefaultFont, font_size=instructionFontSize)
        pushPoseInstruction = VGroup(pushPoseText, instructionRect)

        pushPoseInstruction.next_to(instructionsText, DOWN)

        ## Anim Clip

        animClipRect = instructionRect.copy().center()
        animClipText = Text("Animation Clip (A)", font=DefaultFont, font_size=instructionFontSize)
        animClipInstruction = VGroup(animClipText, animClipRect)

        animClipInstruction.next_to(pushPoseInstruction, DOWN, buff=instructionSpacing)

        ## Blend Input A

        blendInputGroupBuffer = 0.15
        blendInputAShiftDistance = (blendInputGroupBuffer / 2)
        blendInputAShift = DOWN * blendInputAShiftDistance
        blendInputAInstructionGroup = VGroup(pushPoseInstruction, animClipInstruction)

        blendInputARect = SurroundingRoundedRectangle(blendInputAInstructionGroup, blendInputGroupBuffer, corner_radius=0.1, color=GREY_C)
        blendInputARect.shift(blendInputAShift)

        blendInputAGroup = VGroup(blendInputAInstructionGroup, blendInputARect)

        ## 2nd Push

        pushPoseRect2 = instructionRect.copy().center()
        pushPoseText2 = Text("Push Pose", font=DefaultFont, font_size=instructionFontSize)
        pushPoseInstruction2 = VGroup(pushPoseText2, pushPoseRect2)

        pushPoseInstruction2.next_to(animClipInstruction, DOWN, buff=instructionSpacing * 3)

        ## 2nd Anim Clip

        animClipRect2 = instructionRect.copy().center()
        animClipText2 = Text("Animation Clip (B)", font=DefaultFont, font_size=instructionFontSize)
        animClipInstruction2 = VGroup(animClipText2, animClipRect2)

        animClipInstruction2.next_to(pushPoseInstruction2, DOWN, buff=instructionSpacing)

        ## Blend Input B

        blendInputBShiftDistance = (blendInputGroupBuffer / 3) * 2
        blendInputBShift = DOWN * blendInputBShiftDistance
        blendInputBInstructionGroup = VGroup(pushPoseInstruction2, animClipInstruction2)

        blendInputBRect = SurroundingRoundedRectangle(blendInputBInstructionGroup, blendInputGroupBuffer, corner_radius=0.1, color=GREY_C)
        blendInputBRect.shift(blendInputBShift + DOWN * (sizeMul - 1) / 2)

        blendInputBText = Text("Blend Input (B)", font=DefaultFont, font_size=14, fill_color=GREY_C)
        blendInputBText.next_to(blendInputBRect, RIGHT)

        blendInputBGroup = VGroup(blendInputBInstructionGroup, blendInputBRect)

        ## Blend Instr

        blendInstrRect = instructionRect.copy().center()
        blendInstrText = Text("Blend-2", font=DefaultFont, font_size=instructionFontSize)
        blendInstruction = VGroup(blendInstrText, blendInstrRect)

        blendInstruction.next_to(animClipInstruction2, DOWN, buff=instructionSpacing * 3)

        ## Shift

        blendInputAInstructionGroup.shift(blendInputAShift)
        blendInputBInstructionGroup.shift(blendInputBShift + DOWN * (sizeMul - 1) / 2)

        ## Add instructions

        self.add(instructionsText, pushPoseInstruction, animClipInstruction,
                 pushPoseInstruction2, animClipInstruction2, blendInstruction,
                 blendInputARect, blendInputBRect)

        self.wait(0.5)

        ## Add Extra Blend

        blendGroupShiftDistance = (blendInputGroupBuffer / 3) * 2
        blendGroupShift = DOWN * blendGroupShiftDistance

        firstBlendGroup = VGroup(blendInstruction, blendInputAGroup, blendInputBGroup)
        firstBlendGroupRect = SurroundingRoundedRectangle(firstBlendGroup, blendInputGroupBuffer *0.7, corner_radius=0.1, color=GREY_C, opacity=0.5)
        firstBlendGroupRect.shift(blendGroupShift)

        firstBlendText = Text("Blend Input (A)", font=DefaultFont, font_size=14, fill_color=GREY_C)
        firstBlendText.next_to(firstBlendGroupRect, RIGHT, buff=instructionSpacing * 1.5)

        ## Second Blend Input

        pushPoseInstruction3 = pushPoseInstruction.copy().center()
        pushPoseInstruction3.next_to(blendInstruction, DOWN, buff=DEFAULT_MOBJECT_TO_MOBJECT_BUFF + blendGroupShiftDistance)

        ## 2nd Anim Clip

        animClipRect3 = instructionRect.copy().center()
        animClipText3 = Text("Animation Clip (C)", font=DefaultFont, font_size=instructionFontSize)
        animClipInstruction3 = VGroup(animClipText3, animClipRect3)

        animClipInstruction3.next_to(pushPoseInstruction3, DOWN)

        ## Blend Input C

        blendInputCShiftDistance = (blendInputGroupBuffer / 3) * 2
        blendInputCShift = DOWN * blendInputCShiftDistance
        blendInputCInstructionGroup = VGroup(pushPoseInstruction3, animClipInstruction3)

        blendInputCRect = SurroundingRoundedRectangle(blendInputCInstructionGroup, blendInputGroupBuffer, corner_radius=0.1, color=GREY_C)
        blendInputCRect.shift(blendInputCShift + DOWN * (sizeMul - 1) / 2)

        blendInputCText = Text("Blend Input (B)", font=DefaultFont, font_size=14, fill_color=GREY_C)
        blendInputCText.next_to(blendInputCRect, RIGHT).align_to(firstBlendText, LEFT)

        blendInputCGroup = VGroup(blendInputCInstructionGroup, blendInputCRect, blendInputCText)

        blendInputCInstructionGroup.shift(blendInputCShift + DOWN * (sizeMul - 1) / 2)

        ## Blend Instr

        blendInstruction2 = blendInstruction.copy().center()
        blendInstruction2.next_to(animClipInstruction3, DOWN * sizeMul)

        self.play(FadeIn(VGroup(firstBlendGroupRect, firstBlendText), shift=blendGroupShift), firstBlendGroup.animate.shift(blendGroupShift),
                  FadeIn(blendInputCGroup, shift=blendInputCShift), FadeIn(blendInstruction2, shift=blendInputCShift), lag_ratio=0.01)
        self.wait(0.5)

        ## Latest

        self.embed()

class AssetDataSeparation(NScene):
    def construct(self):

        ## Start

        rectStroke = 2.5
        fontSize = 24

        dataRect = RoundedRectangle(1, 0.5, corner_radius=0.1, stroke_width=rectStroke)
        dataText = Text("Data", font=DefaultFont, font_size=fontSize)
        dataTextBox = VGroup(dataRect, dataText)

        assetDataRect = RoundedRectangle(2.5, 0.5, corner_radius=0.1, stroke_width=rectStroke)
        assetDataText = Text("Asset Data", font=DefaultFont, font_size=fontSize)
        assetDataTextBox = VGroup(assetDataRect, assetDataText)

        resourceDataRect = RoundedRectangle(2.5, 0.5, corner_radius=0.1, stroke_width=rectStroke)
        resourceDataText = Text("Resource Data", font=DefaultFont, font_size=fontSize)
        resourceDataTextBox = VGroup(resourceDataRect, resourceDataText)

        runtimeDataRect = RoundedRectangle(2.5, 0.5, corner_radius=0.1, stroke_width=rectStroke)
        runtimeDataText = Text("Runtime Data", font=DefaultFont, font_size=fontSize)
        runtimeDataTextBox = VGroup(runtimeDataRect, runtimeDataText)

        self.play(FadeIn(dataTextBox, shift=UP))
        self.wait(0.5)

        ## Separation 

        srcDataTextBoxes = [dataTextBox, dataTextBox.copy(), dataTextBox.copy()]
        dstDataTextBoxes = [assetDataTextBox, resourceDataTextBox, runtimeDataTextBox]
        VGroup(*dstDataTextBoxes).arrange(RIGHT, buff=1.5)

        self.add(srcDataTextBoxes[1], srcDataTextBoxes[2])

        self.play(*[ReplacementTransform(srcDataTextBox, dstDataTextBox) for srcDataTextBox, dstDataTextBox in zip(srcDataTextBoxes, dstDataTextBoxes)], run_time=2)
        self.wait(0.5)

        ## AssetData

        assetDataFontSize = 18

        newAssetDataRect = RoundedRectangle(2.5, 1.7, corner_radius=0.1, stroke_width=rectStroke)
        newAssetDataRect.align_to(assetDataRect, UL)

        assetDataText1 = Text("Display Name", font=DefaultFont, font_size=assetDataFontSize, fill_color=GREY_C)
        assetDataText2 = Text("Attributes", font=DefaultFont, font_size=assetDataFontSize, fill_color=GREY_C)
        assetDataText3 = Text("Callbacks", font=DefaultFont, font_size=assetDataFontSize, fill_color=GREY_C)
        assetDataText4 = Text("Verbose", font=DefaultFont, font_size=assetDataFontSize, fill_color=GREY_C)

        assetDataTextGroup = VGroup(assetDataText1, assetDataText2, assetDataText3, assetDataText4).arrange(DOWN, buff=0.1)
        assetDataText2.align_to(assetDataText1, LEFT)
        assetDataText3.align_to(assetDataText1, LEFT)
        assetDataText4.align_to(assetDataText1, LEFT)

        assetDataTextGroup.next_to(assetDataText, DOWN, buff=0.2).align_to(assetDataText, LEFT)

        self.play(AnimationGroup(Transform(assetDataRect, newAssetDataRect, run_time=2.5), AnimationGroup(*[ShowCreation(subObject) for subObject in assetDataTextGroup.submobjects], lag_ratio=0.75), lag_ratio=0.3), run_time=2.5)
        self.wait(0.5)

        del newAssetDataRect

        ## ResourceData

        newResourceDataRect = RoundedRectangle(2.5, 0.65, corner_radius=0.1, stroke_width=rectStroke)
        newResourceDataRect.align_to(resourceDataRect, UL)

        resourceDataText1 = Text("Compact & Memory Efficient", font=DefaultFont, font_size=11, fill_color=GREY_C)
        resourceDataText1.next_to(resourceDataText, DOWN, buff=0.1)

        ## RuntimeData

        newRuntimeDataRect = RoundedRectangle(2.5, 0.85, corner_radius=0.1, stroke_width=rectStroke)
        newRuntimeDataRect.align_to(runtimeDataRect, UL)

        runtimeDataText1 = Text("Accessors to Resource Data", font=DefaultFont, font_size=11, fill_color=GREY_C)
        runtimeDataText2 = Text("Small Memory Footprint", font=DefaultFont, font_size=11, fill_color=GREY_C)

        runtimeDataTextGroup = VGroup(runtimeDataText1, runtimeDataText2).arrange(DOWN, buff=0.1)
        runtimeDataTextGroup.next_to(runtimeDataText, DOWN, buff=0.1)

        self.play(AnimationGroup(AnimationGroup(Transform(resourceDataRect, newResourceDataRect), ShowCreation(resourceDataText1), lag_ratio=0.5),
                  AnimationGroup(Transform(runtimeDataRect, newRuntimeDataRect), ShowCreation(runtimeDataText1), ShowCreation(runtimeDataText2), lag_ratio=0.5), lag_ratio=0.25), run_time=2.5)

        self.wait(0.5)

        ## Latest

        self.embed()

class DataVersions(NScene):
    def construct(self):

        ## Start

        rectStroke = 2.5
        fontSize = 24

        srcDataRect = RoundedRectangle(2.1, 0.5, corner_radius=0.1, stroke_width=rectStroke)
        srcDataText = Text("Source Data", font=DefaultFont, font_size=fontSize)
        srcDataTextBox = VGroup(srcDataRect, srcDataText)

        assetDataRect = RoundedRectangle(2.5, 0.5, corner_radius=0.1, stroke_width=rectStroke)
        assetDataText = Text("Asset Data", font=DefaultFont, font_size=fontSize)
        assetDataTextBox = VGroup(assetDataRect, assetDataText)

        resourceDataRect = RoundedRectangle(2.5, 0.5, corner_radius=0.1, stroke_width=rectStroke)
        resourceDataText = Text("Resource Data", font=DefaultFont, font_size=fontSize)
        resourceDataTextBox = VGroup(resourceDataRect, resourceDataText)

        runtimeDataRect = RoundedRectangle(2.5, 0.5, corner_radius=0.1, stroke_width=rectStroke)
        runtimeDataText = Text("Runtime Data", font=DefaultFont, font_size=fontSize)
        runtimeDataTextBox = VGroup(runtimeDataRect, runtimeDataText)

        self.play(AnimationGroup(ShowCreation(srcDataTextBox[1], run_time=0.5), FadeIn(srcDataTextBox[0]), lag_ratio=0.25))

        ## Separation 

        dstDataTextBoxes = [assetDataTextBox, resourceDataTextBox, runtimeDataTextBox]
        VGroup(*dstDataTextBoxes).arrange(RIGHT, buff=1.5).shift(DOWN)

        arrowStrokeWidth = 2.5
        nextSrcDataDownCenter = srcDataTextBox.get_edge_center(DOWN) + UP

        arrows = []
        dstDataTextBoxAnims = []
        for dstDataTextBox in dstDataTextBoxes:
            dstDataUpCenter = dstDataTextBox.get_edge_center(UP)

            xDist = dstDataUpCenter[0] - nextSrcDataDownCenter[0]
            normalizedXDist = min(abs(xDist), 1) * np.sign(xDist)


            arrowStartPos = nextSrcDataDownCenter + (normalizedXDist * RIGHT) * 0.5
            arrowEndPos = dstDataUpCenter - (normalizedXDist * RIGHT) * 1.15

            arrowDir = normalize(arrowEndPos - arrowStartPos)

            arrowDirDotUp = abs(np.dot(arrowDir, RIGHT))

            startOffset = 0.2 * (0.5 + (arrowDirDotUp * 0.5))
            endOffset = startOffset * 0.5

            targetStartPos = arrowStartPos + (arrowDir * startOffset)
            targetEndPos = arrowEndPos - (arrowDir * endOffset)
            
            newArrow = NCurvedArrow(targetStartPos, targetEndPos, angle=0, stroke_width=arrowStrokeWidth)
            arrows.append(newArrow)

            dstDataTextBoxAnims.append(AnimationGroup(AnimationGroup(ShowCreation(dstDataTextBox[1], run_time=0.7), FadeIn(dstDataTextBox[0]), lag_ratio=0.25), ShowCreation(newArrow), lag_ratio=0.4))

        self.play(AnimationGroup(srcDataTextBox.animate.shift(UP), AnimationGroup(*dstDataTextBoxAnims, lag_ratio=0.65), lag_ratio=0.4))
        self.wait(0.5)

        dstDataTextBoxes.remove(runtimeDataTextBox)

        ## Shiftin'

        self.play(AnimationGroup(AnimationGroup(*[FadeOut(arrow) for arrow in arrows], FadeOut(srcDataTextBox), FadeOut(runtimeDataTextBox), lag_ratio=0.1),
                  VGroup(*dstDataTextBoxes).animate.center().arrange(RIGHT, buff=5), lag_ratio=0.45), run_time=2.5)

        ## Compiler

        compilerDataRect = RoundedRectangle(1.95, 0.6, corner_radius=0.1, stroke_width=rectStroke * 1.5)
        compilerDataText = Text("Compiler", font=DefaultFont, font_size=fontSize * 1.25)
        compilerDataTextBox = VGroup(compilerDataRect, compilerDataText)

        compilerArrowOffset = 0.2

        assetDataCompilerArrow = NCurvedArrow(assetDataRect.get_edge_center(RIGHT) + RIGHT * compilerArrowOffset, compilerDataRect.get_edge_center(LEFT) + LEFT * compilerArrowOffset, angle=0, stroke_width=arrowStrokeWidth)
        compilerResourceArrow = NCurvedArrow(compilerDataRect.get_edge_center(RIGHT) + RIGHT * compilerArrowOffset, resourceDataRect.get_edge_center(LEFT)  + LEFT * compilerArrowOffset, angle=0, stroke_width=arrowStrokeWidth)

        self.play(AnimationGroup(AnimationGroup(ShowCreation(compilerDataText, run_time=0.35), FadeIn(compilerDataRect), lag_ratio=0.25), ShowCreation(assetDataCompilerArrow), ShowCreation(compilerResourceArrow), lag_ratio=0.25), run_time=3)
        self.wait(1)

        ## Latest

        self.embed()
