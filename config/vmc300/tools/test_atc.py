#!/usr/bin/env python3
"""Behaviour test of the tool-changer component without LinuxCNC: compiles the C bodies of
components/vmc300_atc.comp and components/vmc300_carousel_sim.comp against stubs (needs a C compiler),
lets the ATC drive the simulated carousel to a sequence of pockets and checks that it stops on each.
    python3 tools/test_atc.py"""
import os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def conv(comp, prefix):
    src = open(os.path.join(HERE, comp)).read()
    head, body = src.split(";;", 1)
    decl, ids = [], []
    for m in re.finditer(r'^\s*(pin|param)\s+(in|out|io|rw|r)\s+(bit|float|s32|u32)\s+(\w+)(\s*=\s*([^\s"]+))?', head, re.M):
        t = {"bit": "int", "float": "double", "s32": "int", "u32": "unsigned"}[m.group(3)]
        decl.append(f"static {t} {prefix}{m.group(4)}{' = ' + m.group(6) if m.group(6) else ''};")
        ids.append(m.group(4))
    for m in re.finditer(r'^\s*variable\s+(\w+)\s+(\w+)', head, re.M):
        decl.append(f"static {m.group(1)} {prefix}{m.group(2)};"); ids.append(m.group(2))
    body = body.replace("#include <rtapi_math.h>", "")
    for i in sorted(ids, key=len, reverse=True):
        body = re.sub(r"\b%s\b" % i, prefix + i, body)
    return "\n".join(decl) + "\n" + body.replace("FUNCTION(_)", f"void {prefix}fn(void)")


HARNESS = r'''
static int run(int target){
  a_target=target; a_start=1; a_fn(); a_start=0;
  for(int i=0;i<200000;i++){
    c_speed = a_active ? a_speed : 0; c_engaged=1; c_fn();
    a_strobe=c_strobe; a_pos1=c_pos1; a_precontrol=c_precontrol; a_fn();
    if(a_done||a_fault) break;
  }
  printf("target %2d -> done=%d fault=%d current=%d carousel=%d\n",target,a_done,a_fault,a_current,c_pocket);
  return a_done && !a_fault && a_current==target && c_pocket==target && c_strobe;
}
int main(void){
  a_enable=1; a_z_top=1; c_pockets=10; c_angle=0.37;      /* not referenced, between pockets */
  int ok=1, seq[]={3,7,1,10,2,2,9};
  for(unsigned k=0;k<sizeof seq/sizeof seq[0];k++) ok&=run(seq[k]);
  a_z_top=0; a_target=4; a_start=1; a_fn(); printf("head not at top -> fault=%d\n",a_fault); ok&=a_fault;
  a_z_top=1; a_target=11; a_start=0; a_fn(); a_start=1; a_fn(); printf("bad pocket -> fault=%d\n",a_fault); ok&=a_fault;
  printf(ok?"ALL OK\n":"FAILED\n"); return !ok;
}'''

if __name__ == "__main__":
    c = "#include <math.h>\n#include <stdio.h>\nstatic double fperiod=0.001;\n"
    c += conv("components/vmc300_atc.comp", "a_") + "\n" + conv("components/vmc300_carousel_sim.comp", "c_") + HARNESS
    d = tempfile.mkdtemp()
    src, exe = os.path.join(d, "t.c"), os.path.join(d, "t")
    open(src, "w").write(c)
    r = subprocess.run(["cc", "-O1", "-Wall", "-o", exe, src, "-lm"], capture_output=True, text=True)
    if r.returncode:
        print(r.stderr); sys.exit(1)
    sys.exit(subprocess.run([exe]).returncode)
