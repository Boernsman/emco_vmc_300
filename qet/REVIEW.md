# VMC300 redraw – review list

Items the transcription flagged as uncertain, per folio. Check them against the scan
(the scan page is named in each folio's title block, field Zeichn.-Nr.).

## Folio 2 – =1FA0.B1  Bl. 1 – EINSPEISUNG HAUPTANTRIEB / ACHSANTRIEBE (scan p.31)
- Overview sheet: all power lines are 3-phase single-line; contacts/breakers drawn as single symbols
- =1FA1.C1-T1 is an autotransformer (one circle with tap), mapped to trafo1 pins 1/3
- =1FA0.C0-T1 three-winding transformer drawn as box with PRI/SEC/18V pins
- Tachos and encoders are mechanically coupled to the motors (solid/dashed shaft lines), not wired; left without nets
- Fan impeller coupled to -E1 not drawn as element (only text)
- capacitor -C1/C2/C3 right side is a short open stub (star point?)
- -A1 rectifier pin names AC/DC/AUX invented (not printed)
- revision 2 Mitt.Nr. still barely legible on new scan (940295?), date 22.02.90
- verified against scan 000672

## Folio 3 – =1FA0.B1  Bl. 2 – HILFSANTRIEBE 3X380V (scan p.32)
- Overview sheet: 3-phase single-line; Q1 motor protection breakers drawn as cb, K1 contacts as no
- =1FV1.D1-T1 three-winding transformer as box; third (right) winding has no drawn connection
- -A1/-A2 dashed box carries both tags =1FV1.D1-A1 and =1FV1.D1-A2
- verified against scan 000672

## Folio 4 – =1FA0.B1  Bl. 3 – VERBRAUCHER 220V (scan p.33)
- Overview single-line: neutral/return conductors not drawn; motor/lamps/socket second pins left open
- right ref reads 2L3N/4.1 on new scan (N partly blotted)
- lamps -E1 are fluorescent tubes (oval with XXX) mapped to lamp; -L1 are their ballast chokes
- socket -X10 mapped to pin type
- verified against scan 000672

## Folio 5 – =1FA0.B1  Bl. 4 – VERBRAUCHER 220V (scan p.34)
- incoming ref 2L3N/3.6: last digit glyph 6/8 ambiguous in font; 3.6 matches the sheet-3 ref position in column 6
- Overview single-line: neutral returns not drawn; fans are mechanically coupled (dashed) to motors, shown only as text
- =1FA1.E3-E1 and =1FB1.E3-E1 joined at motor top (diagonal wire) - both fed from F2
- box text -1FB1.U1-X28 inside =1FB1.U1-A1 used as pin name X28
- verified against scan 000672

## Folio 6 – =1FA0.B1  Bl. 5 – SCHUTZLEITERSYSTEM (scan p.35)
- Protective-earth overview: all lines are PE (dash-dot). Motor PE connections mapped to motor pin V / pin 1 (housing PE terminal), lamps to pin 1
- Transformers/chokes drawn as winding pairs with the PE line between them; modelled as small boxes with one PE pin
- No legend in column 8 (sheet uses all 8 columns as drawing area); x8 set to nominal column-8 border
- Bottom label reads =1FA0.C1-T1 (sheet 1 has =1FA0.C0-T1) - transcribed as printed
- plug contacts -X112.2 ... -X141.1 are cable-shield (SH) connections; their far side is open
- top PE rail has an open right end (~x=985) without text
- -A2 box pin names PE/S1..S8 invented (not printed)
- verified against scan 000672

## Folio 7 – =1FA0.C0 +1FL1 Bl. 1 – NETZEINSPEISUNG (scan p.36)
- -X2 terminal numbers 30/40/50 still blotted on new scan (38/48/58 not excluded)
- -T1 primary rating printed '1,5KVA/L,28A' (first digit malformed also on new scan) - read as 2,28A per sheet =1FA0.B1/1
- -T1 drawn as individual windings: primary R/S/T in delta (each winding = choke element), secondary 115V, 3x'380V' (star point MP) and 3x18V (own star point); shield between primary and secondary (double line) modelled as thin box with PE pin
- MP star point is connected to ground symbol and to ref N/=1FA0.E0/1.2; 18V star point has no further connection
- 115V winding lower end is open on this sheet (label 115V only), modelled as ref '115V'
- branch tap to 2L11/=1FH1.E1/1.2 leaves below fuse =1FA0.E1-F1 (diagonal line)
- ref labels 2L10 (0 slashed, consistent with 2L11 next to it)
- Column 8 legend empty
- verified against scan 000672

## Folio 8 – =1FA0.E0 +1FL1 Bl. 1 – VERBRAUCHER 220V (scan p.37)
- PE connections of chokes, lamp housings and motor drawn as wires to the PE rail; modelled with pe elements
- fan impeller of -E1 (mechanically coupled to motor) only noted in comment
- verified against scan 000672

## Folio 9 – =1FA0.M1 +1FL1 Bl. 1 – SPANNUNGSVERSORGUNG 24V (scan p.38)
- -X1:16,17,18,19,13,20,11,12 have no outgoing wire on this sheet
- -X10:10 and -X10:11 each appear twice on the GND rail (printed so)
- X10:1/X10:2 arrangement: P1 x2 joins at terminal 1, path continues through terminal 2 - exact bridging unclear
- -X10:11 terminals have no upward wire; they only branch GND outputs from the rail
- verified against scan 000672

## Folio 10 – =1FA0.M1 +1FL1 Bl. 2 – STEUERSPANNUNGSVERSORGUNG CNC EB 0 - EB 3 (scan p.39)
- sheet is a table only (CNC inputs E0.0-E3.7 of +1FP1-A50 via X02404 to terminal converter -X530 / connector X0); no wiring drawn, transcribed as texts; table grid approximated by one solid outline
- plotter font draws A like R: '=1FR1' read as =1FA1
- E1.5 /1.6 and E2.7 /3.6 read as 6 (open glyph), E3.2 read /1.8 (closed glyph) on new scan; 6/8 still not fully certain
- E1.3 reference =1FG0.M1/1.5 confirmed
- column 8 legend empty (only '1' markers)
- verified against scan 000672

## Folio 11 – =1FA0.M1 +1FL1 Bl. 3 – STEUERSPANNUNGSVERSORGUNG CNC EB 4 - EB 7 (scan p.40)
- sheet is a table only (CNC inputs E4.0-E7.7 of +1FP1-A51 on X02405 pins 3-34); no wiring, transcribed as texts; table grid approximated by one outline
- bold Blatt/Strompfad digits 6/8: E4.6 still ambiguous on new scan, read 7.6 (sequence 7.5/7.7); E5.6/E5.7 read 8.6
- E6.0-E7.7 have no function entries; column 8 legend empty
- verified against scan 000672

## Folio 12 – =1FA0.M1 +1FL1 Bl. 4 – STEUERSPANNUNGSVERSORGUNG CNC AB0 - AB3 (KLU X502,X503) (scan p.41)
- sheet is a table only (CNC outputs A0.0-A3.7 of +1FP1-A52 on X02402 pins 3-34, A2.x also via terminal converter -X502 connector X0); no wiring, transcribed as texts
- A2.5 reference '=1FV1.M0/1.6': second plant char is a closed glyph (could be M8/MB/M0), /1.6 matches A2.4 glyph; still unclear
- A0.6/A0.7 read 9.6 (open glyph) on new scan
- plotter font A drawn like R: '=1FR1' read as =1FA1; column 8 legend empty
- verified against scan 000672

## Folio 13 – =1FA0.M1 +1FL1 Bl. 5 – SPANNUNGSVERSORGUNG 24V Steuerung 810 M (Not-Aus) (scan p.42)
- -A2 internals (NC-ON contact and lines ending at 'NC-ON') simplified: contact type and termination unclear; modelled as mech_no + small 'NC-ON' box
- -X131:4 and -X131:9 joined by an external bridge (drawn above the pins)
- internal +24V/5L+ and GND bus stubs of -A2 and +24V inside -X530 modelled as ref elements
- PE rail: left PE1/1.3 and right PE1/6.2 both land on -X121 PE pin, earth symbol labelled GND inside
- -X10:29 upper end and -X10:30 lower end are open stubs on this sheet
- -S1 drawn as 3 NC poles (1-4, 2-5, 3-6) with mushroom actuator; modelled as 3 estop elements
- -B1 pin names read +1, 2, B1, A1; A10/B1 belong to 'OP. R3Y 610'
- pin names of -X121 (+24V, 0V, PE) are printed names, not numbers
- PE refs 'PE1/1.3' (3 could be 9) and 'PE1/6.2' (6 could be 8) still ambiguous on new scan; -X10:20 top terminal read 20 (heavy glyph, 28 not excluded)
- verified against scan 000672

## Folio 14 – =1FA0.M1 +1FL1 Bl. 6 – SPANNUNGSVERSORGUNG 24V - I/O-Board, Klemmleistenums. (scan p.43)
- -X530 pins 2 and 4 have no printed number ("X0:"); named X0:?a / X0:?b; they are only internally bridged to X0:3 (+24V) and X0:1 (GND)
- connector pins drawn on the -A5/-X502/-X530 boxes modelled as box pins; -A5 pins read X02403:1 and X02403:3 (print smudged)
- internal bridges inside -X530 modelled as box-to-box-pin nets
- '52L+/1.8' (was 1.6): new scan shows closed glyph, 8 more likely but 6/8 not certain
- verified against scan 000672

## Folio 15 – =1FA0.M1 +1FP1 Bl. 7 – EMCO - MASCHINENSTEUERTAFEL (scan p.44)
- left reference printed '2L+/8.4' or '2L+/6.4' (new scan glyph looks closed, like 8); 6.4 kept since p43 (Blatt 6) points to 2L+/7.4
- S201..S208 feed a coding block (dashed box) whose 4 outputs go to -X201:3..6; internal logic only given as the printed table (texts); output order assumed left->right = X201:3..6 per drawn routing
- connector of pins 2/4 at 'ANZEIGE HAUPTANTRIEB' has no printed tag; pins labelled '2'/'4', the upward stubs end at refs 'siehe Blatt =1FB1.M1 Bl.2'
- -X203:5 is only bridged to -X203:1 inside -A7, its outer side is unwired
- S201-S211 typed pb_no (operator buttons), S212 key_no (key switch, legend 10)
- verified against scan 000672

## Folio 16 – =1FA0.M1 +1FP1 Bl. 8 – EMCO - MASCHINENSTEUERTAFEL (scan p.45)
- circled letters S1/U1/S2/U2 are wire-link markers between the alternative button wiring (<1> or <2>) and -X205; modelled as ref elements with the letter as label
- -S3/-S4 contact numbering: left contact 4(top)/3, right contact 2(top)/1; right contact assumed NC (pb_nc), left NO
- first input plug printed 'X20405:11' (typo confirmed on new scan), transcribed as X02405:11
- -S21 plug pins 24/20/8/16/12/4 (same numbers as -X204) carry no connector tag; mapping A->24, B->20, C->8, D->16, E->12, +24V->4 read from routing; new scan: S21 C pin looks like two digits (10/18?) while -X204 shows single digit 8; kept 8 (pin series 4..24 step 4)
- -X205:6 and -X205:5 have no outside connection (open stubs)
- verified against scan 000672

## Folio 17 – =1FA0.M1 +1FP1 Bl. 9 – EMCO - MASCHINENSTEUERTAFEL (scan p.46)
- verified against scan 000672 (no changes needed)
- internal wiring between LED bar graph and its driver inside -A7 simplified to one link

## Folio 18 – =1FA1.C1 +1FL1 Bl. 1 – STROMVERSORGUNG - Hauptantrieb, Achsantriebe (scan p.47)
- verified against scan 000672
- -X11 bridges below the plug (confirmed on new scan): dots join X11:1-X11:2 and X11:3-X11:4, plus a link from X11:3/4 to a second dot on the X11:2 line; a literal reading would short L and N, transcribed as L = X11:1+2 -> E1:1, N = X11:3+4 -> E1:2
- two +1FL1-X2 terminals on the N line are both clearly printed '15' (x=1057 and x=1218); second one labelled '+1FL1-X2:15?'
- -L2 and -L1 3-phase chokes drawn as boxes; their core bars and the core of -T1 are tied to the PE21 line (T1 core-to-PE link not representable)
- -T1 drawn as star-connected autotransformer (1U1/2U3 taps, common star point); modelled as trafo3 U1..W1 -> U2..W2
- right-hand 1L1...3 reference reads '=1FG0.D1/1.2' on new scan (G still not certain)
- -A1 X9 bus and X25 VBUS: one ref per wire, all to BUS/=1FB1.M1/3.4 resp. VBUS/=1FB1.M1/2.2
- A1 pin read X1:3 (was X1:9; flat-top 3, matches revision 3 '-X1:3/7/8 war 1/2/3'); it has a shield/earth mark and is routed to the -X0 PE pin
- revision 1 terminal reads 'X2:3' on new scan (same glyph as 'E3'); Mitteilungs-Nr. of rev 2 printed '942295', kept 042295

## Folio 19 – =1FA1.M1 +1FL1 Bl. 1 – STEUERUNG - Haupt- u. Achsantriebe (scan p.48)
- verified against scan 000672 (no changes needed)
- -X530 pin numbers still blurred on new scan, read X0:40 / X0:41 (0 vs 8 font); X0:41 only ends on the internal +24V bar, X0:40 passes through to X1:22
- the two Bb wires hang from one reference bar 'Bb/=1FA1.C1/1.3' (vertical text, confirmed); modelled as two refs
- -X502 internals (amplifier fed from +24V driving X0:2, LED from X1:19 to GND/X0:4) simplified to one box

## Folio 20 – =1FB1.D1 +1FL1 Bl. 1 – LÜFTER HAUPTANTRIEB (scan p.49)
- verified against scan 000672
- -Q1 auxiliary contacts 13-14 / 21-22 are not wired on this sheet; cross-reference (vertical text) reads '=1FB1.M1/1.2' on new scan (matches =1FB1.M1 sheet 1 '-Q1 13-14 /1.2'); kept as texts
- 1L11 and 1L21 arrive twice (bus refs 1L11...31 and single refs 1L11/1L21 =1FA1.C1/1.4) and join at dots on -Q1:1 and -Q1:3
- fan wheel below -E1 (mechanical coupling) not transcribed; PE goes to motor housing (pe element)

## Folio 21 – =1FB1.G1 +1FL1 Bl. 1 – HAUPTANTRIEB (scan p.50)
- verified against scan 000672 (no value changes needed)
- X51 contacts under U2 (gr) and 2nd BSd (br) both printed with the ambiguous 0/6/8 glyph; read 8 and 10, consistent with Heidenhain 12-pin assignment (Ua2=8, 0V=10, 0V sensor=11, Up=12, Up sensor=2)
- X50 6th/9th contact (rs / ws) printed with 0/6/8 glyph; read 6 and 8 by elimination
- A1 X53:8 Sh drawn to cable shield (modelled as ref 'Schirm'); X50:12 (gr/rt) tied to X53:7 BSd via dot - interpretation of crossing lines (same on new scan)
- X52:6 Sh goes to shield dot and on to X51:9 (unlabelled wire); X52:1 BSd feeds ws->X51:11 and br->X51:10, X52:2 +5V feeds vl->X51:2 and sw->X51:12 (confirmed)
- A1 signal names U0/U1/U2 with overbars written as /U0 etc.; 'Ukla' confirmed

## Folio 22 – =1FB1.M1 +1FL1 Bl. 1 – HAUPTANTRIEB STEUERUNG (scan p.51)
- verified against scan 000672 (no value changes needed)
- X131.2 2nd contact (bl wire) printed with the same glyph as X132.2:9; read 9 (8 not fully excluded)
- X132.2 numbering 5,6,8,1,3,4,2,12,11,10,9 confirmed on new scan (6/8 glyphs consistent with Heidenhain 12-pin assignment)
- X530 adapter internals: X0:20 straight through to X1:12, X0:21 tied to +24V dot inside; modelled as box pins
- mark next to X0:21 is a dirt speck on the new scan, not a symbol

## Folio 23 – =1FB1.M1 +1FL1 Bl. 2 – HAUPTANTRIEB STEUERUNG (scan p.52)
- verified against scan 000672
- erased area (paper damage, also on new scan) right of X11:25 and around =1FD1.M1-K1 11-12 / R4 / R1: second shield ref reads 'SH.. ...2.M1/1.2', completed as 'Sh1/=1FV2.M1/1.2' from revision 1 'Signalquerv. SH1,Sh1 neu'; R4 value only '56..' legible (560E assumed like R3); R1 tag ('-R?') and value ('..0E') illegible; K1 contact 11 number and R1 right-hand connection (assumed to -10V like R2) are guesses
- rotated refs RFG/=1FA0.M1/3.5 (upper) and RFG/=1FC1.M1/1.1 (lower) confirmed but faint
- X11:25 to X1:22 SE vertical partly faded; assumed continuous; br wire X11:22 to X1:18 also partly faded
- opamp inside A1 (inputs X1:19 +, X1:18 -, output nsoll to X1:20, bridged to X1:21) modelled as small box; X1:19 number faint, 18 clear
- X1:23 BSn bridged to X1:24; RFG is pin 12 (number displaced by the diagonal to the diode)
- X30:1..10 drawn as ribbon to VBUS/=1FA1.C1/1.4 (modelled as flat box, 1:1 pins); X1:16 +10V has no visible wire

## Folio 24 – =1FB1.M1 +1FL1 Bl. 3 – HAUPTANTRIEB STEUERUNG (scan p.53)
- verified against scan 000672 (no value changes needed)
- internal A1 relay contacts (confirmed on new scan): Stillstandsmeldung C=16, n=0 contact 14 (drawn closed), n≠0 contact 15 (open); Betriebsbereit C=22, 20 closed (no external wire), 21 open
- BUS ref '=1FC1.M1/1.6': last digit printed with ambiguous 6/8 glyph; X9 x.1 / x.2 internally bridged pin by pin; BUS flat cables modelled as thin boxes with 1:1 pins
- revision 2 has no name entry

## Folio 25 – =1FC1.G1 +1FL1 Bl. 1 – ACHSANTRIEB X - ACHSE (scan p.54)
- verified against scan 000672
- refs 'ZW/...' confirmed as ZW (not ZK) in new scan
- X7:9 U0 bridged by two dots to X50:8 BSn1 and X50:11 BSn2 (confirmed)
- X7:8 Sh goes via shield dot to X50:12 Sh (gr/rs)
- B2 supply pins both printed '+15V' (and both '0V'); disambiguated here as +15Vb/0Vb
- dashed lines M1-B1-B2 are mechanical couplings, not wires

## Folio 26 – =1FC1.M1 +1FL1 Bl. 1 – ACHSANTRIEB STEUERUNG X - Achse (scan p.55)
- verified against scan 000672
- ref SH/=1FC2.M1/1.2 is the continuation of the dashed X141.1 cable shield (no wire), so it is in no net
- X11:13 (from Sh/=1FC2.M1/1.2) only connects to the lower cable shield
- BUS ref column digits 6/8 still ambiguous in new scan (read 3.6 and 1.6)
- rotated RFG refs confirmed: RFG/=1FB1.M1/2.1, RFG/=1FC2.M1/1.1
- A1 drawn in two places (setpoint input X8:2/3/5 and bus/ready X9, X8:9/10) - two boxes with same tag
- S1 limit switch: actuator drawn 'o--' (roller/plunger), NC 21-22

## Folio 27 – =1FC2.G1 +1FL1 Bl. 1 – ACHSANTRIEB Y - ACHSE (scan p.56)
- verified against scan 000672 (no value changes needed; B2 supply is +5V here vs +15V on p54, confirmed)
- B1 pin 2 name 'Ukla' (tiny print, consistent with p54)
- cable shields (dashed loops) drawn as outlines; X7 shield bonded to Sh line (X7:8/X50:12), encoder shield bonded to SH line (X112.1:9/X111.1:PE)
- dashed mechanical coupling M1-B1-B2 not drawn
- BSn1/BSn2/BSn3 (X50:8/11/6) all tied to U0 (X7:9) by junctions - as read

## Folio 28 – =1FC2.M1 +1FL1 Bl. 1 – ACHSANTRIEB STEUERUNG Y - Achse (scan p.57)
- verified against scan 000672
- X141.1 / A20 pin numbers of bl, rs, gr wires still hidden by connector symbols in new scan: read as 8?, 10?, 9? (21 is clear)
- A50 input of S1 path E3.6 (glyph 6/8 ambiguous, but follows X02404:32=E3.5 on p55 -> X02404:33=E3.6)
- SH/=1FC1.M1/1.3 -> SH/=1FC3.M1/1.3 is a dashed cable shield passing through, modelled as a net between the two refs
- +1FL1-X11:17 lower side goes to the dashed shield of the cable to X8 (outline only, no pin)
- X9 bus pins x.1 and x.2 are looped through inside A1; modelled as nets between box pins; BUS refs over the two groups kept as texts
- X530 internal link X0:45/X0:64 to its +24V rail not modelled beyond net name

## Folio 29 – =1FC3.G1 +1FL1 Bl. 1 – ACHSANTRIEB Z - ACHSE (scan p.58)
- verified against scan 000672
- X122.2 SH pin is clearly printed '8' in new scan (duplicate of Ua2 pin 8) - likely a drawing error; kept as 9? by analogy with =1FC2.G1
- X7 signal names above pins 3 and 2 confirmed printed as l and m (swapped vs Y-axis sheet) - transcribed as printed
- B1 pin 2 name read as 'Ukla' (tiny print); A1 label printed 'A1' without dash, written -A1
- revision text '1 Signalquerv. ZW ab neu' confirmed in new scan (meaning unclear); PE2 ref =1FG0.D1 small print
- cable shields (dashed loops) drawn as outlines; dashed mechanical coupling M1-B1-B2 not drawn

## Folio 30 – =1FC3.M1 +1FL1 Bl. 1 – ACHSANTRIEB STEUERUNG Z - Achse (scan p.59)
- verified against scan 000672 (no value changes; A20 pins SH/9/22/12/25 and wire colours confirmed)
- plug connector at A20 (pins SH, 9, 22, 12, 25) has no printed tag on this sheet (=X141.1 on the Y sheet); pin elements labelled with the pin number only
- SH ref at the vertical line left of X11:21 continues down to the dashed shield of the setpoint cable (shield has no pin)
- F1 thermo contact cable drawn as an oval (cable/shield) bonded to the PE line between PE2/=1FC3.G1/1.5 and PE2/=1FG0.D1/1.2; modelled as outline, PE net only joins the two refs
- X9 bus pins x.1/x.2 looped through inside A1, modelled as nets between box pins
- revision 1 date 16.12.89 (6/8 ambiguous; matches =1FC3.G1 sheet date)

## Folio 31 – =1FD1.M1 +1FL1 Bl. 1 – WERKZEUGWENDER STEUERUNG (scan p.60)
- verified against scan 000672
- right X530 channel X0:8/X0:9, X1:6, X02404:6, A50 E0.3: 6/8 glyphs still ambiguous in new scan; kept by channel pattern
- K1 contact cross-refs 11/21 read =1FB1.M1/2.8 but glyph could be 2.6 in new scan; check against =1FB1.M1 sheet 2
- X502 output module internals simplified to a box
- K1 contact mirror kept as texts; Y1 plug contacts drawn as pin elements
- legend 6 has no English text (confirmed)

## Folio 32 – =1FG0.D1 +1FL1 Bl. 1 – KÜHLMITTELPUMPE 1+2 LEISTUNG (scan p.61)
- Q1 auxiliary contacts 13/14 (NO) and 21/22 (NC) are unwired here (cross ref =1FG0.M1/1.5); kept as text only
- RC suppressor networks -A1/-A2 (star of 3 R-C legs) simplified to boxes with pins U/V/W
- verified against scan 000672

## Folio 33 – =1FG0.M1 +1FL1 Bl. 1 – KÜHLMITTELPUMPE 1+2 STEUERUNG (scan p.62)
- -X502 modules: internal circuit (amplifier, LED, +24V, GND) simplified to a dashed box; X1:20 passes via LED to X0:7 (GND), amplifier output X0:5
- -X530: internal through-line X0:24 -> X1:14 given as a net; X0:25 is internal +24V
- OPTION bracket under column 3-4 (pump 2 circuit is optional)
- verified against scan 000672

## Folio 34 – =1FH1.E1 +1FL1 Bl. 1 – SCHMIERMITTELPUMPE (scan p.63)
- terminal on N line top-left read as +1FL1-X2:16 (filled glyph, could be 18)
- left ref '2L11/=1FA0.C0/1.4' (confirmed) feeds line labelled 2L1
- Q1 bridges 2-4 (bottom) and 3-5 (top) confirmed; aux contacts 13/14, 21/22 drawn but not wired
- vertical text next to Q1 pole 6 reads '=1FH1.M1/1.7' (aux contact cross ref)
- float switch +1FU1-M1 contact 3/4 shown open (NO); red lamp rt between switch output and X100:3
- verified against scan 000672

## Folio 35 – =1FH1.M1 +1FL1 Bl. 1 – SCHMIERMITTELPUMPE STEUERUNG (scan p.64)
- -X502 / -X530 internals simplified (amplifier, LED, +24V); X530 through-line X0:n -> X1:n given as a net
- =1FH1.E1-K1 changeover: wire uses NC 12 -> 11, NO 14 not wired
- pressure switch +1FU1-B1 drawn as NO
- -X502 left output read X0:8 (glyph blurred; X1:21 -> X0:8..10 per X502 numbering pattern 5/7, 11/13, 20/22)
- verified against scan 000672

## Folio 36 – =1FN1.E3 +1FL1 Bl. 1 – RUNDUMWARNLEUCHTE (scan p.65)
- lamp housing wire to PE line (junction at x 480) modelled as a pe element pe1 on the PE net
- left refs '/1.6' (font draws 6 like 8; source page 63 refs sit in column 6)
- N terminal +1FL1-X2:19 confirmed
- legend column 8 has only empty entry 1
- verified against scan 000672

## Folio 37 – =1FN1.M1 +1FL1 Bl. 1 – RUNDUMWARNLEUCHTE STEUERUNG (scan p.66)
- -A52 output changed A2.8 -> A2.6: glyph ambiguous (6/8), but X02402:20/21/22 = A2.1/2/3 and :28 = A3.1 imply :25 = A2.6
- -X502 internals simplified (amplifier, LED, +24V, GND)
- verified against scan 000672

## Folio 38 – =1FP1.M1 +1FL1 Bl. 1 – TÜR-ÜBERWACHUNG (scan p.67)
- S1/S2 door switches drawn as mechanically operated contacts with roller symbol; transcribed as ls_no/ls_nc (13-14 NO, 21-22 NC)
- Two terminals labelled +1FL1-X10:19 (one under each coil) on the GND line
- PLC input E3.2 via X1:29 / X02404:29 (was read :28; consistent with X02404:30 = E3.3 on p64)
- X530 pin X0:56 only connects internally to +24V (no external wire)
- Cross-reference contact tables below coils transcribed as texts
- verified against scan 000672

## Folio 39 – =1FR1.M1 +1FL1 Bl. 1 – AUTOMATISCHES SPANNMITTEL (scan p.68)
- X503 cross reference read /4.6 (glyph 6/8 ambiguous; X502 is /4.5)
- return pins X0:10 / X0:7 carry GND back from the valve
- Valve plug contacts 1/2 labelled -Y1:1/-Y1:2 (only '1','2' printed)
- Internal X503 circuit (amplifier from +24V, LED to GND) simplified into the box
- sheet shows Blatt 1 v. 2 Bl. (sheet 2 not in this set)
- verified against scan 000672

## Folio 40 – =1FB1.M1 +1FL1 Bl. 2 – HAUPTANTRIEB STEUERUNG (scan p.69)
- SCAN IS UPSIDE DOWN: qet/scans/r150/p-69.jpg is rotated 180 deg; all coordinates here refer to the 180-deg-rotated (truly upright) image, i.e. x' = 1719 - x, y' = 1208 - y of the r150 file
- Revision 1 date read 16.12.89 on new scan (6 vs 8 still slightly ambiguous); sheet date 20.11.90 confirmed
- A1 (=1FB1.U1, BUH 2-60/60-34-001-00) modelled as one box; internal op-amp (19 -, 18 +, output nsoll to 20) not modelled; bridges 23-24 and 20-21 drawn above the terminals
- X1:22 (SE) has no wire (revision 3 removed X11:25 -> U1-X1:22)
- X30:1..10 go to a bus line VBUS/=1FA1.C1/1.4; modelled as one ref per pin
- Shield of the lower ws/br cable section (ellipse) connected to X11:25 not modelled as element; SH1/Sh1 refs as printed (upper/lower case differ on drawing)
- =1FD1.M1-K1 contacts 31-32 and 11-12 drawn with common on top (rot 180); NO 34/14 unwired; 21-22/24: 22 wired to X1:7 BSa via loop on the right
- Pin x positions of ws/br in X141.2 (458/497) vs A1 X1:19/18 (464/502) averaged
- verified against scan 000672

## Folio 41 – =1FR1.M1 +1FL1 Bl. 2 – AUTOMATISCHES SPANNMITTEL (scan p.70)
- Third path (X0:18-X0:19 -> E1.0) is a plain wire bridge with no device and no path number
- X0:16 (path 1) and X0:18 (path 3) confirmed on new scan; E0.7, E0.6, E1.0 inputs
- Foot switches S1/S2 drawn as NO contacts 13-14, transcribed as pb_no
- verified against scan 000672

## Folio 42 – =1FV1.D1 +1FL1 Bl. 1 – AUTOMATISCHER TEILAPPARAT WALTER TARM 125 (scan p.71)
- Left supply reference read '1L1...3/=1FG0.D1/1.6' (last digit 6/8 unclear); split into one ref per phase. 1L1..3 lines end bare at x~643 (refs added with phase name only)
- Left PE reference read 'PE2/=1FN1.E3/1.3' (plant letters unclear)
- X2 terminal numbers read 33/43/53 (first one could be 39)
- T1 modelled as a box: primary R,S,T delta; secondary star with MP to N, 380V windings to L1-L3; 115V and 3x18V taps unwired; core/screen tied to PE
- Third motor lead labelled N/W on the drawing (read W). Motor bottom terminal ('Y') joined to X20:10, M1~ and the switch; switch next to the motor drawn as cam-operated NC contact (mech_nc), unlabelled
- X20:2 and X20:3 have pin stubs but no wires
- Sensor cable shield (ellipse) connected to X20 PE; not modelled as an element
- Revision date 18.12.89 vs 10.12.89; Q1 aux contacts 13-14/21-22 are not wired on this sheet
- verified against scan 000672 (this page is equally degraded in the new scan; 6/8 in ref digits, X2 33 and revision date still not resolvable)

## Folio 43 – =1FV1.M1 +1FL1 Bl. 1 – TEILAPPARAT STEUERUNG TARM 125 (scan p.72)
- -X530 lower pin X1:19 / plug X02404:19 confirmed on new scan (9 vs 8 slightly blurred)
- '(2)' inside -A1 outline: meaning unclear
- -X502 drawn as dashed outline with internal optocoupler block (amplifier + LED); internal wiring simplified to IN/OUT/+24V/GND
- K1 NC contact 12 unconnected
- Revision 4 Mittlg.-Nr. reads 014232 on new scan; p69/p70 show 014252 for the same 05.04.90 X530 change (5th digit 3 vs 5 uncertain)
- verified against scan 000672

## Folio 44 – =1FV2.G1 +1FL1 Bl. 1 – AUTOMATISCHER TEILAPPARAT WALTER TANI 125 (scan p.73)
- -X7 Sh pin number read as 9 (smeared, could be 8 which is already U0)
- -X112.2 pin for second +15V read as 12 (new scan still blurred: 12 or 18); second 0V 10, Sh 9
- dashed mechanical couplings motor M1 - B1 - B2 and M1 - Teilapparat A1 not represented
- cable shields (dashed loops) represented as outlines + 'shield' refs; X50-side shield end apparently unconnected
- U0 (X7:8) bridged to X50:6, X50:8, X50:11 (BSn3/BSn1/BSn2) via two dots - read from drawing
- motor housing earth: PE wire of X100 drawn to motor housing, modelled as pe element
- verified against scan 000672 (no value changes; new scan not sharper on X7/X112.2 pin digits)

## Folio 45 – =1FV2.M1 +1FL1 Bl. 1 – TEILAPPARAT STEUERUNG WALTER TANI 125 (scan p.74)
- -X141.2 pin numbers of bl/rs/gr wires read as 8, 10, 5 (still poorly legible on new scan); 21 is clear
- terminals 28/27/26 (27 clear, 28/26 6-vs-8 blurred) carry no strip name; assumed +1FL1-X11 like terminal 4
- upper shield ref is 'SH1/=1FB1.M1/2.3' (new scan; matches SH1 on p69 =1FB1.M1 sheet 2), lower 'Sh1/=1FB1.M1/2.3'; nets named SH / Sh1 as on p69
- X9 bus: each n.1 pin internally bridged to n.2; the .1 pins fed from BUS/=1FC3.M1/1.7 - modelled with one ref per pin
- -X530 +24V printed like '+21V', taken as +24V
- two drawings of the same drive =1FV2.U1-A1 kept as separate boxes (a1a, a1b)
- Revision 2 Mittlg.-Nr. reads 014232 (p69/p70 show 014252 for the same change; 3 vs 5 uncertain)
- verified against scan 000672

## Folio 46 – =1FV2.M1 +1FL1 Bl. 2 – TEILAPPARAT STEUERUNG WALTER TANI 125 (scan p.75)
- -Y1 path has no printed <4> mark; legend 4 'Klemmung' presumably refers to Y1
- -X502 drawn as dashed outline with internal optocoupler block; internal wiring simplified to IN/OUT/+24V/GND
- +1FU1-B1 pressure switch drawn NC (rev 2: was NO)
- A1 changeover confirmed on new scan: pin 1 common (sw, +24V via X0:35), pin 2 closed side (br -> E2.0), pin 3 open side (bl -> X0:53 -> E3.1); X0:54 only +24V
- revision 4 date read 16.11.90 (6/8 still blurred)
- Revision 3 Mittlg.-Nr. 014232 vs 014252 (p69/p70) not resolvable
- verified against scan 000672

## Folio 47 – =1FV2.M1 +1FL1 Bl. 2 – TEILAPPARAT STEUERUNG WALTER TANI 125 (ältere Ausgabe 06.04.90, ÜBERHOLT – siehe vorheriges Blatt) (scan p.76)
- this sheet is an older issue of =1FV2.M1 Blatt 2 (same as p75 without E3.1 / rev 'E3.1 neu'); +1DU1-X1:4 (open side of A1 changeover) has no outgoing wire
- -X502 drawn as dashed outline with internal optocoupler block; internal wiring simplified to IN/OUT/+24V/GND
- X530 / X02404 pin numbers small but consistent with p75 (X1:20/X02404:20, X1:19/X02404:19)
- sheet date 06.04.90 confirmed; revision 4 Mittlg.-Nr. 014232 vs 014252 (p69/p70) not resolvable
- verified against scan 000672

## Folio 48 – =1FA0.F1 +1FL1 Bl. 1 – SICHERHEITSKREIS NOT-AUS / TÜR (NEU) (scan p.101)
- new design: K10 terminal names follow the common S11/S12/S21/S22/S33/S34 scheme – check the chosen module
- two of the three E-stop poles used; third pole spare
- door switch contact type (NC) to verify

## Folio 49 – =1FA0.G1 +1FL1 Bl. 1 – STROMVERSORGUNG 24V / 5V, MESA-ÜBERSICHT (NEU) (scan p.102)
- new design; Mesa connector/TB numbers per Mesa manuals
- 0V bonding between 5V and 24V per Mesa recommendation

## Folio 50 – =1FA0.F2 +1FL1 Bl. 1 – SOLLWERTE / REGLERFREIGABE 7i77 (NEU) (scan p.103)
- generated from docs/io-map.csv
- whether 7i77 ENA may switch RFG directly [TBD-M]; else interposing relays

## Folio 51 – =1FA0.F2 +1FL1 Bl. 2 – GEBER 7i77 (NEU) (scan p.104)
- generated from docs/io-map.csv (duplicate +5V/0V pins collapsed)
- handwheel signal level [TBD-M]

## Folio 52 – =1FA0.F3 +1FL1 Bl. 1 – EINGÄNGE 7i77 E0.0–E1.7 (NEU) (scan p.105)
- generated from docs/io-map.csv – change the map, not this sheet
- input polarity [POL] per hal/hw/mesa.hal still to verify

## Folio 53 – =1FA0.F3 +1FL1 Bl. 2 – EINGÄNGE 7i77 E2.0–E3.7 (NEU) (scan p.106)
- generated from docs/io-map.csv – change the map, not this sheet
- input polarity [POL] per hal/hw/mesa.hal still to verify

## Folio 54 – =1FA0.F3 +1FL1 Bl. 3 – AUSGÄNGE 7i77 A2.x / A0.x (NEU) (scan p.107)
- generated from docs/io-map.csv – change the map, not this sheet
- input polarity [POL] per hal/hw/mesa.hal still to verify

## Folio 55 – =1FA0.F4 +1FL1 Bl. 1 – BEDIENFELD 7i84 E4.0–E5.7 (NEU) (scan p.108)
- generated from docs/io-map.csv – change the map, not this sheet
- input polarity [POL] per hal/hw/mesa.hal still to verify

# Gerätestückliste: Einträge ohne Symbol in den Stromlaufplänen

Tags from the components list that no redrawn symbol carries (often devices drawn only as text,
or a misread tag on one side):

- =1FA0.M1-A5
- =1FA0.M1-A7
- =1FA0.M1-A20
- =1FA0.M1-A21
- =1FA0.M1-A22
- =1FA0.M1-A23
- =1FA0.M1-A24
- =1FA0.M1-A25
- =1FA0.M1-A50
- =1FA0.M1-S1
- =1FB1.G1-F1
- =1FC1.M1-S1
- =1FC2.M1-S1
- =1FC3.G1-F1
- =1FC3.M1-S1
- =1FD1.M1-B1
- =1FD1.M1-B2
- =1FD1.M1-B3
- =1FD1.M1-S1
- =1FD1.M1-Y1
- =1FH1.M1-B1
- =1FR1.M1-B1
- =1FR1.M1-B2
- =1FR1.M1-S1
- =1FR1.M1-S2
- =1FR1.M1-Y1
- =1FR1.M1-Y2
- =1FV1.D1-A1
- =1FV1.D1-A2
- =1FV2.G1-A1
- =1FV2.M1-B1
- =-

# Klemmenpläne / terminal plans

## +1FL1-X1 (Klemmenplan scan p.1)
- verified against scan 000748

## +1FL1-X2 (Klemmenplan scan p.3)
- xref column is a 1-bit 300 dpi scan with filled-in glyphs; xrefs of terminals 1-19 read from shape + context (=1FA0.E0, =1FA1.C1, =1FH1.E1, =1FN1.E3), digits after '/' fairly reliable
- terminal 5 continuation lines: assignment of the three Bemerkung lines (Gerätelüfter 1/2, Überwachung) to the rows is approximate
- terminal 17 to '=1FH1.A1-K1:A2' (A1 vs H1 unclear)
- second 33/43/53 rows (=1FV1.D1-Q1) are not joined by the bridge bar; signal 1L1/1L2/1L3 applied because same terminal number
- verified against scan 000748

## +1FL1-X10 (Klemmenplan scan p.5)
- assignment of Bemerkung labels to individual rows is by vertical position (text sits ~half a row below its row); bracket ends approximate
- terminal 10 to printed '=1FA0.M1-P1::1' (double colon as printed, probably P1:1)
- terminals 27/28 both from '=1FA0.M1+1FP1-X203:2' as printed (28 possibly X203:? different digit)
- xref '/8.2' (rows to X530) could be /0.2 or /6.2; xrefs '/7.8' on 27/28 could be /7.0
- terminal 12 to '=1FA0.M1+1FP1-X02403:3' read as printed
- verified against scan 000748

## +1FL1-X11 (Klemmenplan scan p.7)
- 13/17/21: one bridge bar joins only these shield terminals (skips 14-16, 18-20); cannot be expressed with per-row bridge flags, so bridge=false on all and described in notes
- row between 25 and 26 (xref =1FV2.M1/1.3, no number, no from/to, signal 'Schirm Teilapparat TANI'): has a bridge dot with a faint bar possibly running down to 26-28; bridge left false
- signal for terminal 20 printed '+24V X-Achse' (likely meant Z-Achse) - kept as printed
- X141.1 vs X141.2 connector digit read from 300 dpi, mostly clear; terminal 25 from pin printed 'GD'
- verified against scan 000748

## +1FL1-X12 (Klemmenplan scan p.9)
- 'Thermo Z-Achse' label with short tick; applied to both terminals 1 and 2
- revision date read 06.04.90 (last digit faint)
- verified against scan 000748

## =1FA1.C1-X0 (Klemmenplan scan p.11)
- voltage in signal L1-L3 read '(190V)' (plotter 0/8 ambiguity: could be 180V)
- xref digits /1.3 vs /1.2 for L1-L3 vs L+/L-/PE are small; read as /1.3 and /1.2
- verified against scan 000748

## =1FA1.C1-X1 (Klemmenplan scan p.13)
- sheet.date: printed 06.04.90 (same as revision 1 date); plotter 0/8 ambiguity
- signal column printed ~half/one row below table rows (same on all pages of this set); M assigned to terminal 3 (X0:PE), Bb to 7/8
- verified against scan 000748

## =1FA1.C1-X30 (Klemmenplan scan p.15)
- verified against scan 000748

## =1FB1.U1-X0 (Klemmenplan scan p.17)
- terminal W and to '...M1:W': plotter glyph looks like 'H'; read as W (motor U/V/W)
- PE (row 3) xref read /1.5, PE (row 4) xref /1.3 — 3/5 ambiguous
- verified against scan 000748

## =1FB1.U1-X1 (Klemmenplan scan p.19)
- signal column alignment: every signal is printed ~one row lower than the row it was assigned to here (nistC sits beside terminal 6, BSa beside 8, IF/RFg beside the second 11/12 rows, nSoll beside 19, SE/BSn beside 21/22). Assigned one row up for consistency with pages 7/9 and with X2:12 (nist) <- X1:5; if the literal geometric reading is right, shift all signals down by one row
- signal 'I0-soll EXT 1/2': printed 'I8-soll' (plotter 0/8); could also be 'IB-soll'
- verified against scan 000748

## =1FB1.U1-X2 (Klemmenplan scan p.21)
- signal column printed ~one row below the table rows in both scans (nist beside 13, Bb beside 22, (frei) beside 21); assigned one row up (nist->12 matches X1:5<->X2:12, contact pairs 14/16 and 21/22 -> +24V)
- xref 14 /2.5 vs /2.9 and xref 15/16 /2.6 vs /2.8 still ambiguous in scan 000748
- verified against scan 000748

## =1FB1.U1-X11 (Klemmenplan scan p.23)
- PE row from printed =1FL1-PE:2 (with =, confirmed in scan 000748; page 9 prints +1FL1-PE:2); kept as printed
- bracket span of 2L3 (1-2) and N (3-4) inferred
- verified against scan 000748

## =1FB1.U1-X28 (Klemmenplan scan p.25)
- xref =1FB1.G1/1.4 on both rows: small plotter text, G1 blurred in both scans
- revision 1 date read 27.05.89 (month blurred in scan 000748; matches X2:5 NEU 27.05.89 on Blatt 2)
- signals N/2L3 printed one row below the rows; assigned to terminals 1/2
- verified against scan 000748

## =1FC1.U1-X0 (Klemmenplan scan p.27)
- Bemerkung printed one row below the table rows (Schutzerdung Steller beside 2nd PE); assigned one row up, consistent with the other pages
- A3 to-terminal printed like H, read as W (U/V/W)
- verified against scan 000748

## =1FC1.U1-X8 (Klemmenplan scan p.29)
- strip suffix X8 confirmed in scan 000748 (clearly differs from X0 on Blatt 14)
- sheet of cut off at page edge in both scans, assumed 21
- xref /1.3 vs /1.5 digits small
- verified against scan 000748

## =1FC2.U1-X0 (Klemmenplan scan p.31)
- xref plant tag blurred in both scans: read =1FC2.G1 (matching strip/nach); in scan 000748 rows A1/A2 look like FC2 but A3..PE look more like FC3
- from of PE row printed only -PE:2 (no +1FL1 prefix, confirmed)
- A3 nach terminal read W (prints like H)
- Bemerkung printed one row below the table rows; assigned one row up as on Blatt 14
- verified against scan 000748

## =1FC2.U1-X8 (Klemmenplan scan p.33)
- xref printed =1FC1.G1 on all rows although strip is =1FC2 (confirmed in scan 000748; likely copied from X-axis sheet)
- strip suffix X8 confirmed in scan 000748
- verified against scan 000748

## =1FC3.U1-X0 (Klemmenplan scan p.35)
- A3 to: printed X100:N-like, read as X100:W (U/V/W motor phases)
- signal column printed one row below the table rows; assigned one row up as on Blatt 14/16
- verified against scan 000748

## =1FC3.U1-X8 (Klemmenplan scan p.37)
- strip: header drawn -X8 (unlike slashed 0 on Blatt 18 -X0), confirmed in scan 000748
- revision row number cut off, assumed 1
- verified against scan 000748

## =1FV2.U1-X0 (Klemmenplan scan p.39)
- L+/L- from printed =1FC3.G1-X0:L+/- (confirmed in scan 000748; Blatt 18 has =1FC3.U1-X0 -> =1FV2.U1-X0, so likely means =1FC3.U1-X0); copied as printed
- A3 to printed X100:N-like, read as X100:W
- last PE to printed ...X100:P (confirmed; probably PE truncated)
- PE row 1 from printed -PE:2 (likely +1FL1-PE:2)
- signal column printed one row below the table rows; assigned one row up as on Blatt 14/16/18
- verified against scan 000748

## =1FV2.U1-X8 (Klemmenplan scan p.41)
- xref plant printed '=1FV2.M1' (page 37 uses '=1FC3.G1')
- terminal 9 to ':38' vs ':30' (read 38, consecutive with 39)
- revision row numbers cut off at left edge, assumed 1 (Blatt neu) and 2
- verified against scan 000748 (page 21)

## =1FA0.M1-X121 (Klemmenplan scan p.43)
- xrefs very blurred: first read /5.2 (could be /5.3), others /5.3; 'M1' assumed from strip designation
- terminal '0V' printed as 'ØV'
- verified against scan 000748 (page 22)

## =1FA0.M1-X131 (Klemmenplan scan p.45)
- xref plant blurred, 'M1' assumed from strip designation
- verified against scan 000748 (page 23)

## =1FA0.M1-X1 (Klemmenplan scan p.47)
- xref 1.8 (terminals 12,18): 8/6-ambiguous; scan 000748 shows terminal 17 with an open-topped 6 -> 1.6 (was 1.8), 12/18 kept 1.8
- signal group extents for +24V/GND (bracket ends ~ between rows); terminal 12 assigned no group; terminal 20 '+24V' assignment
- xref printed as '1FA0.M1/x.y' (leading '=' not visible in tiny font), assumed '=1FA0.M1/'
- terminals 14/15 both to +1FL1-X10:10 (read X1Ø:1Ø)
- verified against scan 000748 (page 24)

## =1FA1.C1-X11 (Klemmenplan scan p.49)
- xref 1.8: glyph after the dot is 8/6-ambiguous in the scan; read as 8 (k05 lists X203:2 xref =1FA0.M1/7.8 for the same glyph, k57 also reads 1.8)
- signal column printed ~1 row below the table; mapped 1:1 to terminals 1-4
- verified against scan 000748 (page 25)

## =1FA0.M1-X203 (Klemmenplan scan p.51)
- xref 7.8: glyph after the dot is 8/6-ambiguous in the scan; read as 8 (k05 lists X203:2 xref =1FA0.M1/7.8 for the same glyph, k57 also reads 1.8)
- 'HA' could be 'HR' (plotter A/R); HA = Hauptantrieb assumed
- 'Versorgung EMCO-Bedienteil' appended to terminal 3 signal by bracket interpretation
- verified against scan 000748 (page 26)

## =1FA0.M1-X111.1 (Klemmenplan scan p.53)
- xref 1.8: glyph after the dot is 8/6-ambiguous in the scan; read as 8 (k05 lists X203:2 xref =1FA0.M1/7.8 for the same glyph, k57 also reads 1.8)
- xref device tag in tiny font assumed =1FC2.G1 (same as von)
- verified against scan 000748 (page 27)

## =1FA0.M1-X121.1 (Klemmenplan scan p.55)
- xref 1.8: glyph after the dot is 8/6-ambiguous in the scan; read as 8 (k05 lists X203:2 xref =1FA0.M1/7.8 for the same glyph, k57 also reads 1.8)
- xref device tag in tiny font assumed =1FC3.G1 (same as von); rows 10 and 14 look like '=1FC2.G1' in the scan, possibly a drawing error — not adopted
- von connector read X122.2 while strip is X121.1 (page 53 pairs X111.1 with X112.1)
- verified against scan 000748 (page 28)

## =1FA0.M1-X131.1 (Klemmenplan scan p.57)
- terminal PE from pin read ':2', same as terminal 5 (':2') - one of them may be ':9' or ':7'
- date printed 87.03.89 read as 07.03.89
- verified against scan 000748 (page 29)

## =1FA0.M1-X111.2 (Klemmenplan scan p.59)
- xref digits tiny: PE read /1.7, others /1.8
- revision date read 18.12.89 (could be 16.12.89)
- verified against scan 000748 (page 30)

## =1FA0.M1-X131.2 (Klemmenplan scan p.61)
- xref digits tiny: path after '/1.' read as 7/5/8 per row, 5 vs 6 vs 8 not reliably distinguishable
- xref plant read =1FB1.M1 (could be =1FB1.G1)
- terminal PE and 5 both read from pin ':2'
- verified against scan 000748

## =1FA0.M1-X141.1 (Klemmenplan scan p.63)
- xref digits tiny: /1.2 vs /1.3 per row as read (terminals 14 and 21 read /1.2)
- to pins 10/18/20 printed with plotter 0 (looks like 8): read X11:10, X11:18, X11:20
- verified against scan 000748

## =1FA0.M1-X141.2 (Klemmenplan scan p.65)
- xref digits tiny: /2.2 vs /2.3 and /1.2 vs /1.3 per row as read
- xref device read =1FB1.M1 / =1FV2.M1
- revision date read 18.12.89 (could be 16.12.89); title date printed 88.03.89 read 08.03.89
- terminal 18 to pin read X11:28 (plotter 0/8 ambiguity -> could be 20, but 20 is used on X141.1)
- verified against scan 000748

## =1FB1.G1-X50 (Klemmenplan scan p.67)
- terminals 1 and 12 both read to X53:7
- xref digits tiny: /1.3 vs /1.4 per row as read
- to pin of terminal 9 read X53:10 (printed like 18)
- terminal 2 signal read 'Uklm' (could be 'Ukl m')
- verified against scan 000748

## =1FB1.G1-X51 (Klemmenplan scan p.69)
- first terminal read as '0' (glyph matches the 0 in '10', not the 8 of terminal 8); terminal 2 and 7 absent
- xref last digit /1.6 vs /1.8 on terminals 1, 9, 11, 12 (read as /1.6)
- X52 pins of terminals 5 (:8) and 9 (:6) - 6/8 glyphs ambiguous; chosen so pins 3-9 each appear once
- verified against scan 000748

## =1FC1.G1-X50 (Klemmenplan scan p.71)
- X7 pins of terminals 6, 8, 11 (BSn3/BSn1/BSn2): read as printed (9/9/9) but 9 vs 5/6/8 glyphs are ambiguous; pins 5, 6 and 9 would otherwise be missing/duplicated
- xref /1.3 vs /1.2 on terminals 1-2
- verified against scan 000748

## =1FC2.G1-X50 (Klemmenplan scan p.73)
- X7 pins of terminals 6, 8, 11 (BSn3/BSn1/BSn2): read as printed (9/8/9) but 9 vs 5/6/8 glyphs are ambiguous; pins 5, 6 and 9 would otherwise be missing/duplicated
- xref /1.3 vs /1.2 on terminals 1-2
- terminal 8 pin read :8 (would duplicate terminal 12's :8)
- verified against scan 000748

## =1FC3.G1-X50 (Klemmenplan scan p.75)
- X7 pins of terminals 6, 8, 11 (BSn3/BSn1/BSn2): read as printed (9/8/9) but 9 vs 5/6/8 glyphs are ambiguous; pins 5, 6 and 9 would otherwise be missing/duplicated
- xref /1.3 vs /1.2 on terminals 1-2
- terminal 8 pin read :8 (would duplicate terminal 12's :8)
- xref of terminals 9 and 12 looks like =1FC2.G1/1.4 (2 vs 3 unclear), set to =1FC3.G1/1.4 by context
- signal order k, l, m (differs from X/Y pages k, m, l) as printed
- verified against scan 000748

## =1FV2.G1-X50 (Klemmenplan scan p.77)
- X7 pins of terminals 6, 8, 11 (BSn3/BSn1/BSn2): read as printed (9/9/9) but 9 vs 5/6/8 glyphs are ambiguous; pins 5, 6 and 9 would otherwise be missing/duplicated
- xref /1.3 vs /1.2 on terminals 1-2
- signal order k, l, m as printed
- English title printed 'indexing heat' (sic, head)
- verified against scan 000748
