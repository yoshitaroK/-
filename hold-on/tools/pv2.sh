cd /tmp/claude-0/s/475846330181/scratchpad/h; D=/home/user/-/hold-on/blender; P="nice -n 5 bl/bin/python"; S="640 360"
r(){ o=$1; shift; [ -e kt/$o.npz ] && return; t0=$(date +%s); $P "$@" >k/pv2.out 2>&1; [ -e kt/$o.npz ] && echo "$o $(( $(date +%s)-t0 ))" || { echo "NG $o"; tail -3 k/pv2.out; }; }
for q in on1 on2 off1 off2; do r names_$q $D/sc_tablet.py k/tb3.npz ${q%?} ${q: -1} kt/names_$q 1152 648 8; done
r stand_156.3 $D/sc_apes.py stand k/sd_156.3.npz 156.3 kt/stand_156.3 $S 8
for t in 226.6 229.6 232; do r hand_H_$t $D/sc_hand.py kh/hst1.npz kh/H$t.npz $t kt/hand_H_$t $S 10 H; done
for t in 132.5 135 137; do r climb_$t $D/sc_apes.py climb k/cl_$t.npz $t kt/climb_$t $S 8; done
r rest_87 $D/sc_rest.py k/rs1.npz 87 kt/rest_87 $S 8
r fur_147 $D/sc_fur.py k/furA.npz 147 kt/fur_147 $S 8
r stand_161 $D/sc_apes.py stand k/sd_161.npz 161 kt/stand_161 $S 8 .2
r line1_183 $D/sc_line.py line1 k/l1.npz 183 kt/line1_183 $S 8
r line2_189 $D/sc_line.py line2 k/l2.npz 189 kt/line2_189 $S 8
r line3_195 $D/sc_line.py line3 k/l3.npz 195 kt/line3_195 $S 8
r line4_201 $D/sc_line.py line4 k/l4.npz 201 kt/line4_201 $S 8
r canopy_124.6 $D/sc_canopy.py 124.6 kt/canopy_124.6 $S 8
echo 全部
