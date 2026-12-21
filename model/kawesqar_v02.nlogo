;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
;;; GNU GENERAL PUBLIC LICENSE ;;;
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

;; ----------------------------------------------------------------
;; KAWESQAR v02 (2026-12-10): single model for the original LHS runs and for every additional
;; experiment of the revised manuscript (JASSS 2026:328:1, Draft 06, Table B1).
;; It merges, with no change in any computation, the variants used in those experiments:
;;   b1304a2  kawesqar_v01.nlogo (published model; LHS, EXP-000)
;;   D-005    switches safety-net?, hunt-social-premium?, fitness-form; setup-seeded;
;;            memory of the last 1000 ticks (EXP-012 to 018)
;;   D-009    slider social-gap (uniform compression of social payoffs; EXP-025)
;;   D-011    switch egalitarian? and sliders hunt-premium, sharing-sanction (EXP-028)
;;   D-016    chooser initial-population (paths from three initial populations; EXP-029)
;; Changes with respect to b1304a2 are marked ';; v02'. With the default values
;;   safety-net? = on, hunt-social-premium? = on, fitness-form = "cobb-douglas",
;;   social-gap = 0.3, egalitarian? = off, initial-population = "random"
;; the model is IDENTICAL to b1304a2: same random-number stream, same results with the same seed.
;; The memory of the last 1000 ticks and run-seed only add outputs.
;; Precedence of the social-payoff options: egalitarian? = on ignores hunt-social-premium? and
;; social-gap (as in the D-011 model); otherwise hunt-social-premium? and social-gap apply
;; (as in the D-005/D-009 models).
;; ----------------------------------------------------------------
;; Study cooperation in Kawesqar group
;; Copyright (C) 2023
;; The Goonies
;;
;; This program is free software; you can redistribute it and/or
;; modify it under the terms of the GNU General Public License
;; as published by the Free Software Foundation; either version 3
;; of the License, or (at your option) any later version.
;;
;; This program is distributed in the hope that it will be useful,
;; but WITHOUT ANY WARRANTY; without even the implied warranty of
;; MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
;; GNU General Public License for more details.
;;
;; You should have received a copy of the GNU General Public License
;; along with this program; if not, write to the Free Software
;; Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301, USA.


;;;;;;;;;;;;;;
;;; BREEDS ;;;
;;;;;;;;;;;;;;

breed [people person]

;;;;;;;;;;;;;;;;;
;;; VARIABLES ;;;
;;;;;;;;;;;;;;;;;

globals [
  ;; statistics
  average-whale-hunt
  average-help-others
  average-fitness
  average-resources
  average-social-capital
  average-disabled
  ;community-size
  log-success-prob ; logistic-whaling-success-prob
  mu-high
  mu-low
  mu-medium
  ;; v02 (D-009): means of the social payoff in the published scheme: 0.5 + social-gap and 0.5 - social-gap
  ;; (0.8 and 0.2 with the default social-gap = 0.3; the intermediate mean is mu-medium = 0.5)
  social-high
  social-low
  ;; v02 (D-011): means of the social payoff in the egalitarian scheme: 0.5 + hunt-premium and 0.5 - sharing-sanction
  social-both
  social-none
  ;; v02 (D-005): values of the last 1000 ticks (outputs only)
  hist-hunt
  hist-help
  hist-disabled
  hist-success-prob
  run-seed   ;; v02 (D-005): random seed of the run (only with setup-seeded)
]

people-own [
  ; strategy
  whale-hunt
  help-others
  ; state
  resources
  social-capital
  fitness
  whaling?
  helping?
  disabled?
]

;;;;;;;;;;;;;;;;;;;
;;; MODEL SETUP ;;;
;;;;;;;;;;;;;;;;;;;

to startup
  clear-all
  set-default-shape people "circle"
  reset-ticks
  set mu-low 0.2
  set mu-high 0.8
  set mu-medium 0.5
  ;; v02 (D-009): precision avoids rounding error (social-gap = 0.3 gives exactly 0.8 and 0.2)
  set social-high precision (mu-medium + social-gap) 4
  set social-low precision (mu-medium - social-gap) 4
  ;; v02 (D-011): precision avoids rounding error (p = 0 and s = 0.3 give exactly 0.5 and 0.2)
  set social-both precision (mu-medium + hunt-premium) 4
  set social-none precision (mu-medium - sharing-sanction) 4
  ;; v02 (D-005)
  set hist-hunt []
  set hist-help []
  set hist-disabled []
  set hist-success-prob []
  create-agents
  ;; v02 (D-016): initial propensities other than random (does nothing with "random")
  set-initial-population
end

to create-agents
  create-people n-people [
    set whale-hunt random-float 1
    set help-others random-float 1
    initialize-variables
    update-position
  ]
end

;; v02 (D-016): "all-hunt-and-help" sets both propensities to 1 and "none-hunt-or-help" to 0,
;; with exactly the commands used in the EXP-029 runs (update-position draws random numbers,
;; so the order of the commands matters for reproducibility).
to set-initial-population
  if initial-population = "all-hunt-and-help" [
    ask people [ set whale-hunt 1 set help-others 1 update-position ]
  ]
  if initial-population = "none-hunt-or-help" [
    ask people [ set whale-hunt 0 set help-others 0 update-position ]
  ]
end

;; v02 (D-005): setup with a fixed random seed (for BehaviorSpace). random-seed goes BEFORE startup,
;; because create-agents already draws random numbers; clear-all does not reset the seed.
to setup-seeded [s]
  random-seed s
  startup
  set run-seed s
end

to startup-from-ac
  startup
  ask people [
    set whale-hunt 1
    set help-others 1
    update-position
  ]
end

;;;;;;;;;;;;;;;;;;;;;;
;;; MAIN PROCEDURE ;;;
;;;;;;;;;;;;;;;;;;;;;;

to go

  ; initialize variables
  initialize-variables

  ; take decisions
  take-decisions

  ; whaling harm
  whaling-harm

  ; get resources...
  get-resources

  ; share resources
  share-resources

  ; get socical capital
  get-social-capital

  ; update fitness
  get-fitness

  ; imitate
  imitate-strategies

  ;, update statistics
  update-statistics

  tick
end


;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
;;; OBSERVER'S PROCEDURES ;;;
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

to initialize-variables
  ask people [
    set resources 0
    set social-capital 0
    set fitness 0
    set whaling? False
    set helping? False
    set disabled? False
  ]
end

to take-decisions
  ask people [
    set whaling? ifelse-value (random-float 1 < whale-hunt) [True] [False]
    set helping? ifelse-value (random-float 1 < help-others) [True] [False]
  ]
end

to whaling-harm
  ask people with [whaling? = True] [
    set disabled? ifelse-value (random-float 1 < whaling-harm-prob) [True] [False]
  ]

end

to get-resources ;;new

  ; ...not disabled people get "low" resoruces, disabled people get "zero"
  ask people [
    set resources ifelse-value (disabled? = False) [truncated-normal mu-low] [0]
  ]
  ; whaling success (exclude disabled hunters?)
  set log-success-prob logistic-whaling-success-prob ((count people with [(whaling? = True) and (disabled? = False)]) / n-people) 0.1

  ; ...only whale hunters not disabled
  if (random-float 1 < log-success-prob) [
    ask people with [(disabled? = False) and (whaling? = True)]
      [set resources truncated-normal mu-high ]
  ]
end

to share-resources
 ;; v02 (D-005): with safety-net? = off there is no pool; helpers keep their resources
 ;; (and still receive the social payoff of helping in get-social-capital)
 if safety-net? [
 ; Only people who decide to HELP OTHERS put reosurces in the pool
 ; but any pepople who cooperate (help or hunt) get a share
 let pool sum [resources] of people with [helping? = True]

 let receivers people with [(helping? = True) or (whaling? = True)]
 if any? receivers [
    let share pool / count receivers
    ask people with [helping? = True] [ set resources share ] ; only the share
    ask people with [(helping? = False) and (whaling? = True)] [set resources resources + share] ; increment with the share
 ]
 ]
end

to get-social-capital
  ask people [
   ifelse egalitarian? [
     ;; v02 (D-011): egalitarian scheme, the social payoff depends on sharing (helping):
     ;; hunt and help -> 0.5 + hunt-premium; help only -> 0.5; hunt only or none -> 0.5 - sharing-sanction
     (ifelse
       (helping? = True) and (whaling? = True) [ set social-capital truncated-normal social-both ]
       (helping? = True)                       [ set social-capital truncated-normal mu-medium ]
                                               [ set social-capital truncated-normal social-none ])
   ]
   [
   ;; v02 (D-005): hunt-social-premium? = off -> the social payoff depends only on helping
   ;; (hunt and help = help only = intermediate; hunt only = none = low)
   ifelse hunt-social-premium? [
   ;(ifelse ( (helping? = True))
   (ifelse (
             ; major cooperators
             (helping? = True) and (whaling? = True))
                  [ set social-capital truncated-normal social-high ] ;; v02 (D-009; b1304a2: mu-high)
             ; intermidiate cooperators
             ( (helping? = True) and (whaling? = False))
                  [ set social-capital truncated-normal mu-medium ]
             ( (helping? = False) and (whaling? = True))
                  [ set social-capital truncated-normal mu-medium ]
             ; defectors
                  [ set social-capital truncated-normal social-low ] ;; v02 (D-009; b1304a2: mu-low)
   )
   ]
   [
     set social-capital ifelse-value (helping? = True) [truncated-normal mu-medium] [truncated-normal social-low] ;; v02 (D-005, D-009)
   ]
   ]
  ]
end

to get-fitness
  ask people [
    ;; v02 (D-005): functional form of fitness ("additive" is not used in the manuscript)
    ifelse fitness-form = "additive"
      [ set fitness theta * resources + (1 - theta) * social-capital ]
      [ set fitness (resources ^ theta) * (social-capital ^ (1 - theta)) ]
  ]
end

to imitate-strategies

  ; random tournament
  let agentlist shuffle [who] of people

  while [not empty? agentlist] [

   let a1 first agentlist
   set agentlist but-first agentlist

   if not empty? agentlist [

      let a2 first agentlist
      set agentlist but-first agentlist

      ; Imitation
      ifelse ([fitness] of person a1) < ([fitness] of person a2)
      [ ;; a1 copy a2
        ask person a1 [ set help-others [help-others] of person a2
                        set whale-hunt [whale-hunt] of person a2 ] ]
      [
        ;; a2 copy a1
        ask person a2 [ set help-others [help-others] of person a1
                        set whale-hunt [whale-hunt] of person a1 ] ]
    ]
  ]

  ; Mutation
  ask people [
    if (random-float 1 < mutation-prob) [
                        set whale-hunt random-float 1
                        set help-others random-float 1
    ]
  ]

  ask people [update-position]

end


;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
;;; AGENTS¡ PROCEDURES ;;;
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

to update-position
  set size 0.5
  set color 19 - (fitness * 4)
  setxy (whale-hunt * max-pxcor) ( help-others * max-pycor)
  rt random 360
  fd random-float 2
end

;;;;;;;;;;;;;;;;;;;;;;;;;;;;;
;;; OTHER PROCEDURES ;;;
;;;;;;;;;;;;;;;;;;;;;;;;;;;;;

to-report logistic-whaling-success-prob [x scale]
  ;; Logistic function
  report 1 / (1 + exp( - (x - mu-logistic-whaling-success) / scale))
end

to-report truncated-normal [mu]
  let x random-normal mu 0.1
  set x min list x 1
  set x max list 0 x
  report x
end

to update-statistics
  ; expected behavior
  set average-whale-hunt mean [whale-hunt] of people
  set average-help-others mean [help-others] of people

  ; state variables
  set average-fitness mean [fitness] of people
  set average-resources mean [resources] of people
  set average-social-capital mean [social-capital] of people
  set average-disabled (count people with [disabled? = True] / n-people)
  ;; v02 (D-005): memory of the last 1000 ticks (outputs only)
  set hist-hunt lput average-whale-hunt hist-hunt
  set hist-help lput average-help-others hist-help
  set hist-disabled lput average-disabled hist-disabled
  set hist-success-prob lput log-success-prob hist-success-prob
  if length hist-hunt > 1000 [
    set hist-hunt but-first hist-hunt
    set hist-help but-first hist-help
    set hist-disabled but-first hist-disabled
    set hist-success-prob but-first hist-success-prob
  ]
end

;; v02 (D-005): mean of the last (up to) 1000 values
to-report mean-last [lst]
  report ifelse-value (empty? lst) [0] [mean lst]
end
@#$#@#$#@
GRAPHICS-WINDOW
303
10
674
382
-1
-1
11.0
1
10
1
1
1
0
0
0
1
0
32
0
32
1
1
1
ticks
30.0

BUTTON
7
11
88
45
setup
startup
NIL
1
T
OBSERVER
NIL
NIL
NIL
NIL
1

BUTTON
177
10
247
44
go
go
T
1
T
OBSERVER
NIL
NIL
NIL
NIL
1

SLIDER
6
75
240
108
n-people
n-people
0
1000
1000.0
10
1
NIL
HORIZONTAL

TEXTBOX
16
255
245
273
-- Evolutionary dynamics --
15
0.0
1

TEXTBOX
11
55
161
74
-- General --
15
0.0
1

PLOT
684
11
880
131
whale-hunt
NIL
NIL
0.0
102.0
0.0
10.0
true
false
"" ""
PENS
"default" 2.0 1 -8053223 true "" "histogram sort [100 * precision whale-hunt 2] of people"

SLIDER
10
277
243
310
mutation-prob
mutation-prob
0
0.1
0.01
0.005
1
NIL
HORIZONTAL

SLIDER
8
114
243
147
mu-logistic-whaling-success
mu-logistic-whaling-success
0
1.5
0.5
0.01
1
NIL
HORIZONTAL

TEXTBOX
450
391
534
409
whale-hunt
15
0.0
1

TEXTBOX
291
388
313
406
0
15
0.0
1

TEXTBOX
665
389
684
416
1
15
0.0
1

PLOT
686
263
883
383
average resources
NIL
NIL
0.0
10.0
0.0
1.0
true
false
"" ""
PENS
"resources" 1.0 0 -16777216 true "" "plot average-resources"
"pen-1" 1.0 2 -2674135 true "" "plot mu-low"
"pen-2" 1.0 2 -13345367 true "" "plot mu-high"

PLOT
889
10
1086
130
average whale hunt
NIL
NIL
0.0
10.0
0.0
1.0
true
false
"" ""
PENS
"default" 1.0 0 -16777216 true "" "plot average-whale-hunt"

PLOT
687
389
885
509
average disabled
NIL
NIL
0.0
10.0
0.0
0.5
true
false
"" ""
PENS
"default" 1.0 0 -16777216 true "" "plot average-disabled"

BUTTON
96
11
170
44
go-once
go
NIL
1
T
OBSERVER
NIL
NIL
NIL
NIL
1

SLIDER
9
154
243
187
whaling-harm-prob
whaling-harm-prob
0
1
0.46
0.01
1
NIL
HORIZONTAL

PLOT
685
137
882
257
help-others
NIL
NIL
0.0
102.0
0.0
10.0
true
false
"" ""
PENS
"default" 2.0 1 -16777216 true "" "histogram sort [100 * precision help-others 2] of people"

PLOT
890
138
1087
258
average help others
NIL
NIL
0.0
10.0
0.0
1.0
true
false
"" ""
PENS
"default" 1.0 0 -16777216 true "" "plot average-help-others"

TEXTBOX
254
168
302
206
help-\nothers
15
0.0
1

TEXTBOX
282
10
305
29
1
15
0.0
1

PLOT
891
264
1088
384
average social-capital
NIL
NIL
0.0
10.0
0.0
1.0
true
false
"" ""
PENS
"default" 1.0 0 -16777216 true "" "plot average-social-capital"
"pen-1" 1.0 2 -2674135 true "" "plot mu-low"
"pen-2" 1.0 2 -13345367 true "" "plot mu-high"

SLIDER
10
215
244
248
theta
theta
0
1
0.35
0.05
1
NIL
HORIZONTAL

TEXTBOX
187
199
260
217
Resources
12
0.0
1

TEXTBOX
11
199
87
217
Social-capital
12
0.0
1

PLOT
892
389
1089
510
average fitness
NIL
NIL
0.0
10.0
0.0
1.0
true
false
"" ""
PENS
"default" 1.0 0 -16777216 true "" "plot average-fitness"

TEXTBOX
14
322
284
340
-- Variants (D-005, D-009) --
13
0.0
1

SWITCH
10
343
243
376
safety-net?
safety-net?
0
1
-1000

SWITCH
10
381
243
414
hunt-social-premium?
hunt-social-premium?
0
1
-1000

CHOOSER
10
419
243
464
fitness-form
fitness-form
"cobb-douglas" "additive"
0

SLIDER
10
469
243
502
social-gap
social-gap
0
0.45
0.3
0.05
1
NIL
HORIZONTAL

TEXTBOX
14
512
284
530
-- Egalitarian specification (D-011) --
13
0.0
1

SWITCH
10
533
243
566
egalitarian?
egalitarian?
1
1
-1000

SLIDER
10
571
243
604
hunt-premium
hunt-premium
0
0.3
0.0
0.01
1
NIL
HORIZONTAL

SLIDER
10
609
243
642
sharing-sanction
sharing-sanction
0
0.5
0.3
0.01
1
NIL
HORIZONTAL

TEXTBOX
14
652
284
670
-- Initial population (D-016) --
13
0.0
1

CHOOSER
10
673
243
718
initial-population
initial-population
"random" "all-hunt-and-help" "none-hunt-or-help"
0
@#$#@#$#@
## WHAT IS IT?

A stylized agent-based model of risky cooperation inspired by Kawésqar whaling (JASSS 2026:328:1, revised version). At each tick, every agent decides (i) whether to join a collective hunt whose success depends on how many unharmed agents take part, and in which each participant may be harmed, and (ii) whether to contribute its resources to a pool shared among helpers and hunters. Propensities to hunt and to help spread by payoff-biased imitation of a fitness that combines material resources r and a social payoff c: F = r^θ · c^(1−θ).

Version v02 is a single model for the published runs (commit b1304a2, the Latin hypercube) and for every additional experiment of the revised manuscript (Appendix B, Table B1). With the default values of the new controls it is identical to the published model: same random-number stream and the same results for the same seed.

## HOW IT WORKS

Sequence of a tick (procedure go): initialize-variables, take-decisions, whaling-harm, get-resources, share-resources, get-social-capital, get-fitness, imitate-strategies, update-statistics. See the ODD protocol in Appendix A of the manuscript.

## HOW TO USE IT

General parameters: n-people (N), mu-logistic-whaling-success (μ), whaling-harm-prob (probability of harm), theta (θ, weight of resources in fitness) and mutation-prob (m).

Variants (defaults reproduce the published model):

- safety-net? (on). Off: there is no pool; helpers keep their resources and still receive the social payoff of helping (model without redistribution).
- hunt-social-premium? (on). Off: the social payoff depends only on helping (mean 0.5 if the agent helps, 0.5 − social-gap otherwise).
- fitness-form ("cobb-douglas"). "additive" (θ·r + (1−θ)·c) is kept from the D-005 model but is not used in the manuscript.
- social-gap (0.3). Uniform compression of social payoffs: means 0.5 + d (hunt and help), 0.5 (one of the two) and 0.5 − d (neither).
- egalitarian? (off). On: the social payoff depends on sharing: 0.5 + hunt-premium (hunt and help), 0.5 (help only), 0.5 − sharing-sanction (no help, whether or not the agent hunts). When on, hunt-social-premium? and social-gap are ignored. The pool is still controlled by safety-net? (on in every egalitarian run).
- hunt-premium (p, 0) and sharing-sanction (s, 0.3): parameters of the egalitarian specification.
- initial-population ("random"). "all-hunt-and-help": both propensities equal to 1; "none-hunt-or-help": both equal to 0.

Setup: the setup button runs startup (random seed). For reproducible runs use setup-seeded S, which fixes the random seed S before creating the agents and stores it in run-seed. Outputs: average-whale-hunt, average-help-others, average-disabled, log-success-prob and, as summaries of the last 1,000 ticks, mean-last hist-hunt, mean-last hist-help, mean-last hist-disabled and mean-last hist-success-prob.

## BEHAVIORSPACE EXPERIMENTS

Every experiment is named after its entry in the project's experiment log (EXP-NNN) and uses the same random seeds as the original runs, so that each row can be reproduced exactly:

- EXP-000_LHS-template: template of the published Latin hypercube runs (the design itself is generated by the notebook lhsampling.ipynb of the repository).
- EXP-012: direct sweep θ × harm, steps of 0.05, with and without redistribution (Figure 2; Appendix E).
- EXP-013: focal points, 20 replicates.
- EXP-014: no social premium for hunting.
- EXP-015, EXP-016, EXP-017: μ = 0.25, μ = 0.75 and m = 0.05, with and without redistribution (Appendix E).
- EXP-018: recheck of one cell without redistribution (not reported in the manuscript).
- EXP-025: uniform compression of social payoffs (Appendix F).
- EXP-028: egalitarian specification (Appendix F).
- EXP-029: paths to the regimes from three initial populations (Appendix C).

## CREDITS AND REFERENCES

Santos, J. I., Galán, J. M., Ahedo, V., Álvarez, M. R. & Briz i Godino, I. Kawesqarcoop. Zenodo, https://doi.org/10.5281/zenodo.21454819; https://github.com/jismartin/kawesqarcoop. License: GPL v3 (see the Code tab).

@#$#@#$#@
default
true
0
Polygon -7500403 true true 150 5 40 250 150 205 260 250

airplane
true
0
Polygon -7500403 true true 150 0 135 15 120 60 120 105 15 165 15 195 120 180 135 240 105 270 120 285 150 270 180 285 210 270 165 240 180 180 285 195 285 165 180 105 180 60 165 15

arrow
true
0
Polygon -7500403 true true 150 0 0 150 105 150 105 293 195 293 195 150 300 150

box
false
0
Polygon -7500403 true true 150 285 285 225 285 75 150 135
Polygon -7500403 true true 150 135 15 75 150 15 285 75
Polygon -7500403 true true 15 75 15 225 150 285 150 135
Line -16777216 false 150 285 150 135
Line -16777216 false 150 135 15 75
Line -16777216 false 150 135 285 75

bug
true
0
Circle -7500403 true true 96 182 108
Circle -7500403 true true 110 127 80
Circle -7500403 true true 110 75 80
Line -7500403 true 150 100 80 30
Line -7500403 true 150 100 220 30

butterfly
true
0
Polygon -7500403 true true 150 165 209 199 225 225 225 255 195 270 165 255 150 240
Polygon -7500403 true true 150 165 89 198 75 225 75 255 105 270 135 255 150 240
Polygon -7500403 true true 139 148 100 105 55 90 25 90 10 105 10 135 25 180 40 195 85 194 139 163
Polygon -7500403 true true 162 150 200 105 245 90 275 90 290 105 290 135 275 180 260 195 215 195 162 165
Polygon -16777216 true false 150 255 135 225 120 150 135 120 150 105 165 120 180 150 165 225
Circle -16777216 true false 135 90 30
Line -16777216 false 150 105 195 60
Line -16777216 false 150 105 105 60

car
false
0
Polygon -7500403 true true 300 180 279 164 261 144 240 135 226 132 213 106 203 84 185 63 159 50 135 50 75 60 0 150 0 165 0 225 300 225 300 180
Circle -16777216 true false 180 180 90
Circle -16777216 true false 30 180 90
Polygon -16777216 true false 162 80 132 78 134 135 209 135 194 105 189 96 180 89
Circle -7500403 true true 47 195 58
Circle -7500403 true true 195 195 58

circle
false
0
Circle -7500403 true true 0 0 300

circle 2
false
0
Circle -7500403 true true 0 0 300
Circle -16777216 true false 30 30 240

cow
false
0
Polygon -7500403 true true 200 193 197 249 179 249 177 196 166 187 140 189 93 191 78 179 72 211 49 209 48 181 37 149 25 120 25 89 45 72 103 84 179 75 198 76 252 64 272 81 293 103 285 121 255 121 242 118 224 167
Polygon -7500403 true true 73 210 86 251 62 249 48 208
Polygon -7500403 true true 25 114 16 195 9 204 23 213 25 200 39 123

cylinder
false
0
Circle -7500403 true true 0 0 300

dot
false
0
Circle -7500403 true true 90 90 120

face happy
false
0
Circle -7500403 true true 8 8 285
Circle -16777216 true false 60 75 60
Circle -16777216 true false 180 75 60
Polygon -16777216 true false 150 255 90 239 62 213 47 191 67 179 90 203 109 218 150 225 192 218 210 203 227 181 251 194 236 217 212 240

face neutral
false
0
Circle -7500403 true true 8 7 285
Circle -16777216 true false 60 75 60
Circle -16777216 true false 180 75 60
Rectangle -16777216 true false 60 195 240 225

face sad
false
0
Circle -7500403 true true 8 8 285
Circle -16777216 true false 60 75 60
Circle -16777216 true false 180 75 60
Polygon -16777216 true false 150 168 90 184 62 210 47 232 67 244 90 220 109 205 150 198 192 205 210 220 227 242 251 229 236 206 212 183

fish
false
0
Polygon -1 true false 44 131 21 87 15 86 0 120 15 150 0 180 13 214 20 212 45 166
Polygon -1 true false 135 195 119 235 95 218 76 210 46 204 60 165
Polygon -1 true false 75 45 83 77 71 103 86 114 166 78 135 60
Polygon -7500403 true true 30 136 151 77 226 81 280 119 292 146 292 160 287 170 270 195 195 210 151 212 30 166
Circle -16777216 true false 215 106 30

flag
false
0
Rectangle -7500403 true true 60 15 75 300
Polygon -7500403 true true 90 150 270 90 90 30
Line -7500403 true 75 135 90 135
Line -7500403 true 75 45 90 45

flower
false
0
Polygon -10899396 true false 135 120 165 165 180 210 180 240 150 300 165 300 195 240 195 195 165 135
Circle -7500403 true true 85 132 38
Circle -7500403 true true 130 147 38
Circle -7500403 true true 192 85 38
Circle -7500403 true true 85 40 38
Circle -7500403 true true 177 40 38
Circle -7500403 true true 177 132 38
Circle -7500403 true true 70 85 38
Circle -7500403 true true 130 25 38
Circle -7500403 true true 96 51 108
Circle -16777216 true false 113 68 74
Polygon -10899396 true false 189 233 219 188 249 173 279 188 234 218
Polygon -10899396 true false 180 255 150 210 105 210 75 240 135 240

house
false
0
Rectangle -7500403 true true 45 120 255 285
Rectangle -16777216 true false 120 210 180 285
Polygon -7500403 true true 15 120 150 15 285 120
Line -16777216 false 30 120 270 120

leaf
false
0
Polygon -7500403 true true 150 210 135 195 120 210 60 210 30 195 60 180 60 165 15 135 30 120 15 105 40 104 45 90 60 90 90 105 105 120 120 120 105 60 120 60 135 30 150 15 165 30 180 60 195 60 180 120 195 120 210 105 240 90 255 90 263 104 285 105 270 120 285 135 240 165 240 180 270 195 240 210 180 210 165 195
Polygon -7500403 true true 135 195 135 240 120 255 105 255 105 285 135 285 165 240 165 195

line
true
0
Line -7500403 true 150 0 150 300

line half
true
0
Line -7500403 true 150 0 150 150

pentagon
false
0
Polygon -7500403 true true 150 15 15 120 60 285 240 285 285 120

person
false
0
Circle -7500403 true true 110 5 80
Polygon -7500403 true true 105 90 120 195 90 285 105 300 135 300 150 225 165 300 195 300 210 285 180 195 195 90
Rectangle -7500403 true true 127 79 172 94
Polygon -7500403 true true 195 90 240 150 225 180 165 105
Polygon -7500403 true true 105 90 60 150 75 180 135 105

plant
false
0
Rectangle -7500403 true true 135 90 165 300
Polygon -7500403 true true 135 255 90 210 45 195 75 255 135 285
Polygon -7500403 true true 165 255 210 210 255 195 225 255 165 285
Polygon -7500403 true true 135 180 90 135 45 120 75 180 135 210
Polygon -7500403 true true 165 180 165 210 225 180 255 120 210 135
Polygon -7500403 true true 135 105 90 60 45 45 75 105 135 135
Polygon -7500403 true true 165 105 165 135 225 105 255 45 210 60
Polygon -7500403 true true 135 90 120 45 150 15 180 45 165 90

sheep
false
15
Circle -1 true true 203 65 88
Circle -1 true true 70 65 162
Circle -1 true true 150 105 120
Polygon -7500403 true false 218 120 240 165 255 165 278 120
Circle -7500403 true false 214 72 67
Rectangle -1 true true 164 223 179 298
Polygon -1 true true 45 285 30 285 30 240 15 195 45 210
Circle -1 true true 3 83 150
Rectangle -1 true true 65 221 80 296
Polygon -1 true true 195 285 210 285 210 240 240 210 195 210
Polygon -7500403 true false 276 85 285 105 302 99 294 83
Polygon -7500403 true false 219 85 210 105 193 99 201 83

square
false
0
Rectangle -7500403 true true 30 30 270 270

square 2
false
0
Rectangle -7500403 true true 30 30 270 270
Rectangle -16777216 true false 60 60 240 240

star
false
0
Polygon -7500403 true true 151 1 185 108 298 108 207 175 242 282 151 216 59 282 94 175 3 108 116 108

target
false
0
Circle -7500403 true true 0 0 300
Circle -16777216 true false 30 30 240
Circle -7500403 true true 60 60 180
Circle -16777216 true false 90 90 120
Circle -7500403 true true 120 120 60

tree
false
0
Circle -7500403 true true 118 3 94
Rectangle -6459832 true false 120 195 180 300
Circle -7500403 true true 65 21 108
Circle -7500403 true true 116 41 127
Circle -7500403 true true 45 90 120
Circle -7500403 true true 104 74 152

triangle
false
0
Polygon -7500403 true true 150 30 15 255 285 255

triangle 2
false
0
Polygon -7500403 true true 150 30 15 255 285 255
Polygon -16777216 true false 151 99 225 223 75 224

truck
false
0
Rectangle -7500403 true true 4 45 195 187
Polygon -7500403 true true 296 193 296 150 259 134 244 104 208 104 207 194
Rectangle -1 true false 195 60 195 105
Polygon -16777216 true false 238 112 252 141 219 141 218 112
Circle -16777216 true false 234 174 42
Rectangle -7500403 true true 181 185 214 194
Circle -16777216 true false 144 174 42
Circle -16777216 true false 24 174 42
Circle -7500403 false true 24 174 42
Circle -7500403 false true 144 174 42
Circle -7500403 false true 234 174 42

turtle
true
0
Polygon -10899396 true false 215 204 240 233 246 254 228 266 215 252 193 210
Polygon -10899396 true false 195 90 225 75 245 75 260 89 269 108 261 124 240 105 225 105 210 105
Polygon -10899396 true false 105 90 75 75 55 75 40 89 31 108 39 124 60 105 75 105 90 105
Polygon -10899396 true false 132 85 134 64 107 51 108 17 150 2 192 18 192 52 169 65 172 87
Polygon -10899396 true false 85 204 60 233 54 254 72 266 85 252 107 210
Polygon -7500403 true true 119 75 179 75 209 101 224 135 220 225 175 261 128 261 81 224 74 135 88 99

wheel
false
0
Circle -7500403 true true 3 3 294
Circle -16777216 true false 30 30 240
Line -7500403 true 150 285 150 15
Line -7500403 true 15 150 285 150
Circle -7500403 true true 120 120 60
Line -7500403 true 216 40 79 269
Line -7500403 true 40 84 269 221
Line -7500403 true 40 216 269 79
Line -7500403 true 84 40 221 269

wolf
false
0
Polygon -16777216 true false 253 133 245 131 245 133
Polygon -7500403 true true 2 194 13 197 30 191 38 193 38 205 20 226 20 257 27 265 38 266 40 260 31 253 31 230 60 206 68 198 75 209 66 228 65 243 82 261 84 268 100 267 103 261 77 239 79 231 100 207 98 196 119 201 143 202 160 195 166 210 172 213 173 238 167 251 160 248 154 265 169 264 178 247 186 240 198 260 200 271 217 271 219 262 207 258 195 230 192 198 210 184 227 164 242 144 259 145 284 151 277 141 293 140 299 134 297 127 273 119 270 105
Polygon -7500403 true true -1 195 14 180 36 166 40 153 53 140 82 131 134 133 159 126 188 115 227 108 236 102 238 98 268 86 269 92 281 87 269 103 269 113

x
false
0
Polygon -7500403 true true 270 75 225 30 30 225 75 270
Polygon -7500403 true true 30 75 75 30 270 225 225 270
@#$#@#$#@
NetLogo 6.4.0
@#$#@#$#@
@#$#@#$#@
@#$#@#$#@
<experiments>
  <experiment name="EXP-000_LHS-template_published-model" repetitions="10" runMetricsEveryStep="false">
    <setup>startup</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <metric>average-fitness</metric>
    <metric>average-resources</metric>
    <metric>average-social-capital</metric>
    <metric>average-disabled</metric>
    <runMetricsCondition>ticks &gt; 30000</runMetricsCondition>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.01" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="whaling-harm-prob">
      <value value="0.15" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.6" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="1000" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="theta">
      <value value="0.5" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-012_direct-sweep_net-on-off" repetitions="3" runMetricsEveryStep="false">
    <setup>setup-seeded (501000000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <metric>mean-last hist-success-prob</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <steppedValueSet variable="theta" first="0" step="0.05" last="1" />
    <steppedValueSet variable="whaling-harm-prob" first="0" step="0.05" last="1" />
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="200" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.01" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;random&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-013_focal-points_net-on-off" repetitions="20" runMetricsEveryStep="false">
    <setup>setup-seeded (502000000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <metric>mean-last hist-success-prob</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <enumeratedValueSet variable="theta">
      <value value="0.05" />
      <value value="0.2" />
      <value value="0.5" />
      <value value="0.6" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="whaling-harm-prob">
      <value value="0.3" />
      <value value="0.45" />
      <value value="0.5" />
      <value value="0.7" />
      <value value="0.9" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="200" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.01" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;random&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-014_no-hunting-premium" repetitions="2" runMetricsEveryStep="false">
    <setup>setup-seeded (503000000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <metric>mean-last hist-success-prob</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <steppedValueSet variable="theta" first="0" step="0.1" last="1" />
    <steppedValueSet variable="whaling-harm-prob" first="0" step="0.1" last="1" />
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="200" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.01" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;random&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-015_easier-hunts_mu025" repetitions="2" runMetricsEveryStep="false">
    <setup>setup-seeded (504000000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <metric>mean-last hist-success-prob</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <steppedValueSet variable="theta" first="0" step="0.1" last="1" />
    <steppedValueSet variable="whaling-harm-prob" first="0" step="0.1" last="1" />
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="200" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.25" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.01" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;random&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-016_harder-hunts_mu075" repetitions="2" runMetricsEveryStep="false">
    <setup>setup-seeded (505000000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <metric>mean-last hist-success-prob</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <steppedValueSet variable="theta" first="0" step="0.1" last="1" />
    <steppedValueSet variable="whaling-harm-prob" first="0" step="0.1" last="1" />
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="200" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.75" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.01" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;random&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-017_higher-mutation_m005" repetitions="2" runMetricsEveryStep="false">
    <setup>setup-seeded (506000000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <metric>mean-last hist-success-prob</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <steppedValueSet variable="theta" first="0" step="0.1" last="1" />
    <steppedValueSet variable="whaling-harm-prob" first="0" step="0.1" last="1" />
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="200" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.05" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;random&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-018_recheck_no-net_th05_h09" repetitions="100" runMetricsEveryStep="false">
    <setup>setup-seeded (508000000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <metric>mean-last hist-success-prob</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <enumeratedValueSet variable="theta">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="whaling-harm-prob">
      <value value="0.9" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="safety-net?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="200" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.01" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;random&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-025_uniform-compression_social-gap" repetitions="3" runMetricsEveryStep="false">
    <setup>setup-seeded (903000000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <metric>mean-last hist-success-prob</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <steppedValueSet variable="theta" first="0" step="0.05" last="1" />
    <steppedValueSet variable="whaling-harm-prob" first="0" step="0.05" last="1" />
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
      <value value="0.2" />
      <value value="0.1" />
      <value value="0.05" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="200" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.01" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;random&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-028_egalitarian-specification" repetitions="3" runMetricsEveryStep="false">
    <setup>setup-seeded (1102000000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <metric>mean-last hist-success-prob</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <steppedValueSet variable="theta" first="0" step="0.1" last="1" />
    <steppedValueSet variable="whaling-harm-prob" first="0" step="0.1" last="1" />
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
      <value value="0.05" />
      <value value="0.1" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
      <value value="0.2" />
      <value value="0.1" />
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="200" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.01" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;random&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-029_paths_R-HH" repetitions="10" runMetricsEveryStep="false">
    <setup>setup-seeded (1601010000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <metric>mean [whale-hunt] of people</metric>
    <metric>mean [help-others] of people</metric>
    <metric>average-disabled</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <runMetricsCondition>ticks &lt; 1000 or ticks mod 100 = 0</runMetricsCondition>
    <enumeratedValueSet variable="theta">
      <value value="0.2" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="whaling-harm-prob">
      <value value="0.7" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="200" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.01" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;random&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-029_paths_R-HL" repetitions="10" runMetricsEveryStep="false">
    <setup>setup-seeded (1601020000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <metric>mean [whale-hunt] of people</metric>
    <metric>mean [help-others] of people</metric>
    <metric>average-disabled</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <runMetricsCondition>ticks &lt; 1000 or ticks mod 100 = 0</runMetricsCondition>
    <enumeratedValueSet variable="theta">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="whaling-harm-prob">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="200" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.01" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;random&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-029_paths_R-LL" repetitions="10" runMetricsEveryStep="false">
    <setup>setup-seeded (1601030000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <metric>mean [whale-hunt] of people</metric>
    <metric>mean [help-others] of people</metric>
    <metric>average-disabled</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <runMetricsCondition>ticks &lt; 1000 or ticks mod 100 = 0</runMetricsCondition>
    <enumeratedValueSet variable="theta">
      <value value="0.6" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="whaling-harm-prob">
      <value value="0.9" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="200" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.01" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;random&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-029_paths_R-FR" repetitions="30" runMetricsEveryStep="false">
    <setup>setup-seeded (1601040000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <metric>mean [whale-hunt] of people</metric>
    <metric>mean [help-others] of people</metric>
    <metric>average-disabled</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <runMetricsCondition>ticks &lt; 1000 or ticks mod 100 = 0</runMetricsCondition>
    <enumeratedValueSet variable="theta">
      <value value="0.6" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="whaling-harm-prob">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="200" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.01" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;random&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-029_paths_R-L569" repetitions="30" runMetricsEveryStep="false">
    <setup>setup-seeded (1601050000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <metric>mean [whale-hunt] of people</metric>
    <metric>mean [help-others] of people</metric>
    <metric>average-disabled</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <runMetricsCondition>ticks &lt; 1000 or ticks mod 100 = 0</runMetricsCondition>
    <enumeratedValueSet variable="theta">
      <value value="0.32499229112810063" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="whaling-harm-prob">
      <value value="0.32450748823737385" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="168" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.009544250391443387" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.09033301021087345" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;random&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-029_paths_C1-HH" repetitions="10" runMetricsEveryStep="false">
    <setup>setup-seeded (1602010000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <metric>mean [whale-hunt] of people</metric>
    <metric>mean [help-others] of people</metric>
    <metric>average-disabled</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <runMetricsCondition>ticks &lt; 1000 or ticks mod 100 = 0</runMetricsCondition>
    <enumeratedValueSet variable="theta">
      <value value="0.2" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="whaling-harm-prob">
      <value value="0.7" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="200" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.01" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;all-hunt-and-help&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-029_paths_C1-HL" repetitions="10" runMetricsEveryStep="false">
    <setup>setup-seeded (1602020000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <metric>mean [whale-hunt] of people</metric>
    <metric>mean [help-others] of people</metric>
    <metric>average-disabled</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <runMetricsCondition>ticks &lt; 1000 or ticks mod 100 = 0</runMetricsCondition>
    <enumeratedValueSet variable="theta">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="whaling-harm-prob">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="200" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.01" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;all-hunt-and-help&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-029_paths_C1-LL" repetitions="10" runMetricsEveryStep="false">
    <setup>setup-seeded (1602030000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <metric>mean [whale-hunt] of people</metric>
    <metric>mean [help-others] of people</metric>
    <metric>average-disabled</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <runMetricsCondition>ticks &lt; 1000 or ticks mod 100 = 0</runMetricsCondition>
    <enumeratedValueSet variable="theta">
      <value value="0.6" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="whaling-harm-prob">
      <value value="0.9" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="200" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.01" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;all-hunt-and-help&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-029_paths_C1-FR" repetitions="30" runMetricsEveryStep="false">
    <setup>setup-seeded (1602040000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <metric>mean [whale-hunt] of people</metric>
    <metric>mean [help-others] of people</metric>
    <metric>average-disabled</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <runMetricsCondition>ticks &lt; 1000 or ticks mod 100 = 0</runMetricsCondition>
    <enumeratedValueSet variable="theta">
      <value value="0.6" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="whaling-harm-prob">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="200" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.01" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;all-hunt-and-help&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-029_paths_C1-L569" repetitions="30" runMetricsEveryStep="false">
    <setup>setup-seeded (1602050000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <metric>mean [whale-hunt] of people</metric>
    <metric>mean [help-others] of people</metric>
    <metric>average-disabled</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <runMetricsCondition>ticks &lt; 1000 or ticks mod 100 = 0</runMetricsCondition>
    <enumeratedValueSet variable="theta">
      <value value="0.32499229112810063" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="whaling-harm-prob">
      <value value="0.32450748823737385" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="168" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.009544250391443387" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.09033301021087345" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;all-hunt-and-help&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-029_paths_C0-HH" repetitions="10" runMetricsEveryStep="false">
    <setup>setup-seeded (1603010000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <metric>mean [whale-hunt] of people</metric>
    <metric>mean [help-others] of people</metric>
    <metric>average-disabled</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <runMetricsCondition>ticks &lt; 1000 or ticks mod 100 = 0</runMetricsCondition>
    <enumeratedValueSet variable="theta">
      <value value="0.2" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="whaling-harm-prob">
      <value value="0.7" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="200" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.01" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;none-hunt-or-help&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-029_paths_C0-HL" repetitions="10" runMetricsEveryStep="false">
    <setup>setup-seeded (1603020000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <metric>mean [whale-hunt] of people</metric>
    <metric>mean [help-others] of people</metric>
    <metric>average-disabled</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <runMetricsCondition>ticks &lt; 1000 or ticks mod 100 = 0</runMetricsCondition>
    <enumeratedValueSet variable="theta">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="whaling-harm-prob">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="200" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.01" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;none-hunt-or-help&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-029_paths_C0-LL" repetitions="10" runMetricsEveryStep="false">
    <setup>setup-seeded (1603030000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <metric>mean [whale-hunt] of people</metric>
    <metric>mean [help-others] of people</metric>
    <metric>average-disabled</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <runMetricsCondition>ticks &lt; 1000 or ticks mod 100 = 0</runMetricsCondition>
    <enumeratedValueSet variable="theta">
      <value value="0.6" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="whaling-harm-prob">
      <value value="0.9" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="200" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.01" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;none-hunt-or-help&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-029_paths_C0-FR" repetitions="30" runMetricsEveryStep="false">
    <setup>setup-seeded (1603040000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <metric>mean [whale-hunt] of people</metric>
    <metric>mean [help-others] of people</metric>
    <metric>average-disabled</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <runMetricsCondition>ticks &lt; 1000 or ticks mod 100 = 0</runMetricsCondition>
    <enumeratedValueSet variable="theta">
      <value value="0.6" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="whaling-harm-prob">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="200" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.5" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.01" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;none-hunt-or-help&quot;" />
    </enumeratedValueSet>
  </experiment>
  <experiment name="EXP-029_paths_C0-L569" repetitions="30" runMetricsEveryStep="false">
    <setup>setup-seeded (1603050000 + behaviorspace-run-number)</setup>
    <go>go</go>
    <timeLimit steps="50000" />
    <metric>run-seed</metric>
    <metric>average-whale-hunt</metric>
    <metric>average-help-others</metric>
    <metric>mean [whale-hunt] of people</metric>
    <metric>mean [help-others] of people</metric>
    <metric>average-disabled</metric>
    <metric>mean-last hist-hunt</metric>
    <metric>mean-last hist-help</metric>
    <metric>mean-last hist-disabled</metric>
    <runMetricsCondition>ticks &lt; 1000 or ticks mod 100 = 0</runMetricsCondition>
    <enumeratedValueSet variable="theta">
      <value value="0.32499229112810063" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="whaling-harm-prob">
      <value value="0.32450748823737385" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="safety-net?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-social-premium?">
      <value value="true" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="fitness-form">
      <value value="&quot;cobb-douglas&quot;" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="n-people">
      <value value="168" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mu-logistic-whaling-success">
      <value value="0.009544250391443387" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="mutation-prob">
      <value value="0.09033301021087345" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="social-gap">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="egalitarian?">
      <value value="false" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="hunt-premium">
      <value value="0" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="sharing-sanction">
      <value value="0.3" />
    </enumeratedValueSet>
    <enumeratedValueSet variable="initial-population">
      <value value="&quot;none-hunt-or-help&quot;" />
    </enumeratedValueSet>
  </experiment>
</experiments>
@#$#@#$#@
@#$#@#$#@
default
0.0
-0.2 0 0.0 1.0
0.0 1 1.0 0.0
0.2 0 0.0 1.0
link direction
true
0
Line -7500403 true 150 150 90 180
Line -7500403 true 150 150 210 180
@#$#@#$#@
0
@#$#@#$#@
