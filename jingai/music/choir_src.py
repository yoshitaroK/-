"""合唱サンプル: MuseScore General (MIT) の Choir Aahs / Voice Oohs を半音2つおきに書き出す"""
import mido, subprocess, sys, os
out, prog = sys.argv[1], int(sys.argv[2]); T = 480
m = mido.MidiFile(ticks_per_beat=T); t = mido.MidiTrack(); m.tracks.append(t); t.append(mido.MetaMessage('set_tempo', tempo=1000000)); t.append(mido.Message('program_change', program=prog)); t.append(mido.Message('control_change', control=7, value=110))
for k, n in enumerate(range(38, 90, 2)): t.append(mido.Message('note_on', note=n, velocity=92, time=0 if k == 0 else T)); t.append(mido.Message('note_off', note=n, velocity=0, time=T * 8))
m.save(out + '.mid'); subprocess.run(['fluidsynth', '-ni', '-R', '0', '-C', '0', '-g', '0.8', '-r', '48000', '-F', out + '.wav', '/usr/share/sounds/sf3/MuseScore_General.sf3', out + '.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
