package com.bubblewashkingdom.ride;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.Arrays;
import java.util.Random;

/** Reads parts of a file the way the phone's web view does it: size from available(), skip, read to the end. */
public final class FirstBytesTest {
    static byte[] webView(InputStream stream, int first, int last) throws IOException {
        int size = stream.available();
        if (last < 0 || last >= size) last = size - 1;
        int expected = last - first + 1;
        for (long skip = first; skip > 0; ) {
            long n = stream.skip(skip);
            if (n <= 0) throw new IOException("could not skip");
            skip -= n;
        }
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        byte[] part = new byte[32768];
        for (int n; (n = stream.read(part, 0, Math.min(part.length, Math.max(1, stream.available())))) > 0; ) out.write(part, 0, n);
        if (out.size() != expected) throw new IOException(out.size() + " bytes instead of " + expected);
        return out.toByteArray();
    }
    public static void main(String[] none) throws IOException {
        byte[] file = new byte[300001];
        new Random(7).nextBytes(file);
        int[][] parts = {{0, -1}, {0, 0}, {0, 99}, {1, 1}, {5000, 9000}, {150000, 299999}, {299000, 300000}, {200000, -1}, {300000, -1}};
        for (int[] p : parts) {
            InputStream stream = new ByteArrayInputStream(file);
            if (p[1] >= 0 && p[1] < file.length - 1) stream = new FirstBytes(stream, p[1] + 1);
            byte[] got = webView(stream, p[0], p[1]);
            int end = p[1] < 0 ? file.length : p[1] + 1;
            if (!Arrays.equals(got, Arrays.copyOfRange(file, p[0], end))) throw new IOException("wrong bytes for " + p[0] + "-" + p[1]);
        }
        FirstBytes few = new FirstBytes(new ByteArrayInputStream(file), 3);
        if (few.read() != (file[0] & 255) || few.skip(9) != 2 || few.read() != -1 || few.available() != 0) throw new IOException("single bytes");
        System.out.println(parts.length + " parts of a video file: all bytes right.");
    }
}
