package org.maxfactory.proofworld;

import android.app.Activity;
import android.content.SharedPreferences;
import android.graphics.Typeface;
import android.os.Bundle;
import android.view.Gravity;
import android.webkit.WebView;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;
import org.json.JSONTokener;

/** Android owns display, input and persistence. Only the bundled MAX engine computes state. */
public final class MainActivity extends Activity {
    private WebView runtime;
    private TextView map, info;
    private SharedPreferences storage;
    private String saved, engine;
    private boolean busy, ready;

    private static String checksum(String state) {
        try {
            byte[] digest = java.security.MessageDigest.getInstance("SHA-256")
                    .digest(state.getBytes(java.nio.charset.StandardCharsets.UTF_8));
            return android.util.Base64.encodeToString(digest, android.util.Base64.NO_WRAP);
        } catch (java.security.NoSuchAlgorithmException impossible) {
            throw new IllegalStateException(impossible);
        }
    }

    @Override public void onCreate(Bundle bundle) {
        super.onCreate(bundle);
        ScrollView scroll = new ScrollView(this);
        LinearLayout page = new LinearLayout(this);
        page.setOrientation(LinearLayout.VERTICAL);
        int pad = (int) (32 * getResources().getDisplayMetrics().density);
        page.setPadding(0, pad, 0, pad);
        scroll.addView(page);
        map = new TextView(this);
        map.setGravity(Gravity.CENTER);
        map.setTypeface(Typeface.MONOSPACE);
        map.setTextSize(23);
        page.addView(map);
        info = new TextView(this);
        info.setGravity(Gravity.CENTER);
        page.addView(info);
        for (String[] row : new String[][] {
                {"north", "advance"}, {"west", "east"}, {"south", "enter"}, {"greet", "help"}}) {
            LinearLayout bar = new LinearLayout(this);
            page.addView(bar);
            for (String action : row) {
                Button button = new Button(this);
                button.setText(action.equals("enter") ? "Away time" : action);
                button.setOnClickListener(v -> run(action));
                bar.addView(button, new LinearLayout.LayoutParams(0, -2, 1));
            }
        }
        setContentView(scroll);
        storage = getSharedPreferences("max.proof-world.v1", MODE_PRIVATE);
        try {
            saved = storage.getString("state", "");
        } catch (ClassCastException invalidSave) {
            info.setText("Unreadable local save. Restore a verified copy.");
            return;
        }
        if ((storage.contains("state") || storage.contains("digest")) &&
                (saved.isEmpty() || !checksum(saved).equals(storage.getAll().get("digest")))) {
            info.setText("Invalid local save. Restore a verified copy.");
            return;
        }
        try (InputStream input = getAssets().open("engine.js")) {
            ByteArrayOutputStream data = new ByteArrayOutputStream();
            byte[] buf = new byte[4096];
            int n;
            while ((n = input.read(buf)) != -1) data.write(buf, 0, n);
            engine = data.toString("UTF-8");
        } catch (IOException e) {
            info.setText("Local engine unavailable");
            return;
        }
        // No navigation, JS bridge, remote content or HTML UI.
        try {
            runtime = new WebView(this);
        } catch (RuntimeException unavailable) {
            info.setText("An enabled, compatible Android System WebView is required.");
            return;
        }
        runtime.getSettings().setAllowFileAccess(false);
        runtime.getSettings().setAllowContentAccess(false);
        runtime.getSettings().setBlockNetworkLoads(true);
        runtime.getSettings().setJavaScriptEnabled(true);
        run("open");
    }

    private void run(String action) {
        if (busy || runtime == null || (!ready && !action.equals("open"))) return;
        busy = true;
        String script = (ready ? "" : engine + "\n;") + "globalThis.proofWorld("
                + JSONObject.quote(action) + "," + JSONObject.quote(saved) + ","
                + System.currentTimeMillis() + ")";
        runtime.evaluateJavascript(script, raw -> {
            if (runtime == null) return;
            try {
                Object value = new JSONTokener(raw).nextValue();
                if (!(value instanceof String)) throw new JSONException("No response");
                JSONObject result = new JSONObject((String) value);
                JSONArray cells = result.getJSONArray("cells");
                if (cells.length() != 49) throw new JSONException("Invalid grid");
                StringBuilder grid = new StringBuilder();
                for (int i = 0; i < cells.length(); i++) {
                    JSONObject c = cells.getJSONObject(i);
                    grid.append(c.getBoolean("player") ? (c.getBoolean("guide") ? "*" : "@")
                            : c.getBoolean("guide") ? "G"
                            : c.getBoolean("obstacle") ? "#" : ".");
                    grid.append(i % 7 == 6 ? "\n" : " ");
                }
                String details = "@ Explorer   G Guide   * Both   # Rock\nHour " + result.getLong("hour")
                        + " · Reputation " + result.getInt("reputation") + "\n"
                        + result.getString("reply") + "\n" + result.getString("event");
                String next = result.getString("save");
                if (!saved.equals(storage.getString("state", "")) ||
                        !storage.edit().putString("state", next).putString("digest", checksum(next)).commit()) {
                    ready = false;
                    info.setText("Save conflict or write failed. Reopen Proof World.");
                    return;
                }
                saved = next;
                ready = true;
                map.setText(grid);
                info.setText(details);
            } catch (JSONException | RuntimeException error) {
                info.setText(ready ? "Action unavailable here" : "Check local save and Android WebView");
            } finally {
                busy = false;
            }
        });
    }

    @Override protected void onDestroy() {
        if (runtime != null) runtime.destroy();
        runtime = null;
        super.onDestroy();
    }
}
