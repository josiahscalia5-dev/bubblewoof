package com.bubblewashkingdom.ride;

import java.io.FilterInputStream;
import java.io.IOException;
import java.io.InputStream;

/**
 * A file from its beginning up to a certain byte.
 *
 * A video player asks for parts of a file ("bytes 5000 to 9000"). The web view skips to the
 * beginning of the part by itself, in the stream the app hands over, and reads on until the
 * stream ends. So it has to get the file from byte 0, and the stream has to end with the part.
 */
final class FirstBytes extends FilterInputStream {
    private int left;

    FirstBytes(InputStream file, int count) {
        super(file);
        left = count;
    }

    @Override public int available() throws IOException {
        return Math.min(left, super.available());
    }

    @Override public long skip(long n) throws IOException {
        long done = super.skip(Math.min(n, left));
        if (done > 0) left -= done;
        return done;
    }

    @Override public int read() throws IOException {
        if (left <= 0) return -1;
        int b = super.read();
        if (b >= 0) left--;
        return b;
    }

    @Override public int read(byte[] to, int from, int n) throws IOException {
        if (n == 0) return 0;
        if (left <= 0) return -1;
        int done = super.read(to, from, Math.min(left, n));
        if (done > 0) left -= done;
        return done;
    }
}
