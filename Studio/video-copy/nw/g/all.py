# all.py FROM TO : film pictures without him, his foam and splashes -> lm/NNN.png, what was filled -> um/NNN.png. Finished pictures are skipped.
exec(open("/tmp/claude-0/s/518830892029/scratchpad/nw/g/lama.py").read().split('if __name__')[0])
cv2.setNumThreads(1); os.makedirs("lm",exist_ok=True); os.makedirs("um",exist_ok=True)
for n in range(int(sys.argv[1]),int(sys.argv[2])):
    if os.path.exists(f"lm/{n:03d}.png"): continue
    u=U(n); cv2.imwrite(f"um/{n:03d}.png",u*255); cv2.imwrite(f"lm/{n:03d}.png",lama(src(n),u).clip(0,255).round().astype(np.uint8))
