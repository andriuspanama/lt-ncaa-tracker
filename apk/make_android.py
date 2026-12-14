"""Sukuria Android valdiklio projektą (android/ aplanką). Paleidžiama iš .github/workflows/android.yml. Projektą sukuria į apk/android/."""
import os
FILES = {}

FILES["settings.gradle"] = r'''pluginManagement {
    repositories { google(); mavenCentral(); gradlePluginPortal() }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories { google(); mavenCentral() }
}
rootProject.name = "lt-ncaa-widget"
include ':app'
'''

FILES["build.gradle"] = r'''plugins {
    id 'com.android.application' version '8.5.2' apply false
}
'''

FILES["gradle.properties"] = r'''org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=false
android.nonTransitiveRClass=true
'''

FILES["app/build.gradle"] = r'''plugins {
    id 'com.android.application'
}

android {
    namespace 'lt.ncaa.tracker'
    compileSdk 34

    defaultConfig {
        applicationId 'lt.ncaa.tracker'
        minSdk 21
        targetSdk 34
        versionCode = Integer.parseInt(System.getenv('VER_CODE') ?: '1')
        versionName = '1.' + (System.getenv('VER_CODE') ?: '0')
    }

    buildTypes {
        release {
            minifyEnabled false
            signingConfig signingConfigs.debug   // paprastas parašas: APK įdiegiamas be raktų
        }
    }

    compileOptions {
        sourceCompatibility JavaVersion.VERSION_1_8
        targetCompatibility JavaVersion.VERSION_1_8
    }

    lint {
        checkReleaseBuilds false
        abortOnError false
    }
}

tasks.withType(JavaCompile).configureEach {
    options.encoding = 'UTF-8'
}
'''

FILES["app/src/main/AndroidManifest.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <uses-permission android:name="android.permission.INTERNET" />

    <application
        android:allowBackup="false"
        android:icon="@drawable/ic_launcher"
        android:label="@string/app_name"
        android:theme="@android:style/Theme.DeviceDefault.NoActionBar">

        <activity
            android:name=".MainActivity"
            android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>

        <receiver
            android:name=".WidgetProvider"
            android:exported="true">
            <intent-filter>
                <action android:name="android.appwidget.action.APPWIDGET_UPDATE" />
            </intent-filter>
            <meta-data
                android:name="android.appwidget.provider"
                android:resource="@xml/widget_info" />
        </receiver>
    </application>
</manifest>
'''

FILES["app/src/main/res/values/strings.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">LT NCAA</string>
    <string name="widget_desc">Vakaro geriausias lietuvis NCAA</string>
</resources>
'''

FILES["app/src/main/res/xml/widget_info.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android"
    android:minWidth="250dp"
    android:minHeight="110dp"
    android:targetCellWidth="4"
    android:targetCellHeight="2"
    android:updatePeriodMillis="1800000"
    android:initialLayout="@layout/widget"
    android:resizeMode="horizontal|vertical"
    android:widgetCategory="home_screen"
    android:description="@string/widget_desc" />
'''

FILES["app/src/main/res/drawable/widget_bg.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <gradient android:startColor="#14405F" android:endColor="#0A0D16" android:angle="315" />
    <corners android:radius="22dp" />
    <stroke android:width="1dp" android:color="#22FFFFFF" />
</shape>
'''

FILES["app/src/main/res/drawable/tag_bg.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#FF8A2A" />
    <corners android:radius="6dp" />
</shape>
'''

FILES["app/src/main/res/drawable/ic_launcher.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="48dp"
    android:height="48dp"
    android:viewportWidth="48"
    android:viewportHeight="48">
    <path
        android:fillColor="#FF8A2A"
        android:pathData="M24,24m-22,0a22,22 0 1,1 44,0a22,22 0 1,1 -44,0" />
    <path
        android:strokeColor="#1A0C00"
        android:strokeWidth="2"
        android:pathData="M2,24L46,24 M24,2L24,46 M8,8C16,16 16,32 8,40 M40,8C32,16 32,32 40,40" />
</vector>
'''

def _layout():
    rows = ""
    for i in range(10):
        rows += f"""
        <LinearLayout
            android:id="@+id/r{i}"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="5dp"
            android:orientation="vertical"
            android:visibility="gone">
            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:orientation="horizontal">
                <TextView
                    android:id="@+id/r{i}_res"
                    android:layout_width="16dp"
                    android:layout_height="wrap_content"
                    android:textSize="12sp"
                    android:textStyle="bold" />
                <TextView
                    android:id="@+id/r{i}_main"
                    android:layout_width="0dp"
                    android:layout_height="wrap_content"
                    android:layout_weight="1"
                    android:ellipsize="end"
                    android:maxLines="1"
                    android:textColor="#F4EFE6"
                    android:textSize="12sp" />
            </LinearLayout>
            <TextView
                android:id="@+id/r{i}_pl"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginLeft="16dp"
                android:ellipsize="end"
                android:maxLines="1"
                android:textColor="#9AA3B5"
                android:textSize="10sp" />
        </LinearLayout>"""
    stat = lambda i, label: f"""
            <LinearLayout
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_marginRight="16dp"
                android:orientation="vertical">
                <TextView
                    android:id="@+id/{i}"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:textColor="#F4EFE6"
                    android:textSize="26sp"
                    android:textStyle="bold" />
                <TextView
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:text="{label}"
                    android:textColor="#9AA3B5"
                    android:textSize="10sp" />
            </LinearLayout>"""
    return f"""<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/root"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="@drawable/widget_bg"
    android:gravity="center_vertical"
    android:orientation="horizontal"
    android:padding="14dp">

    <LinearLayout
        android:id="@+id/left"
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:gravity="center_vertical"
        android:orientation="horizontal">

        <ImageView
            android:id="@+id/photo"
            android:layout_width="84dp"
            android:layout_height="100dp"
            android:layout_marginRight="12dp"
            android:scaleType="centerCrop" />

        <LinearLayout
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:orientation="vertical">

            <TextView
                android:id="@+id/kicker"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:maxLines="1"
                android:text="KRAUNAMA…"
                android:textColor="#FF8A2A"
                android:textSize="10sp"
                android:textStyle="bold" />

            <TextView
                android:id="@+id/name"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:ellipsize="end"
                android:maxLines="1"
                android:textColor="#F4EFE6"
                android:textSize="20sp"
                android:textStyle="bold" />

            <TextView
                android:id="@+id/meta"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:ellipsize="end"
                android:maxLines="2"
                android:textColor="#9AA3B5"
                android:textSize="12sp" />

            <LinearLayout
                android:id="@+id/stats"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="6dp"
                android:orientation="horizontal">{stat("pts", "tšk.")}{stat("reb", "atk.")}{stat("ast", "perd.")}
            </LinearLayout>

            <TextView
                android:id="@+id/tag"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_marginTop="4dp"
                android:background="@drawable/tag_bg"
                android:paddingLeft="7dp"
                android:paddingRight="7dp"
                android:paddingTop="2dp"
                android:paddingBottom="2dp"
                android:textColor="#1A0C00"
                android:textSize="10sp"
                android:textStyle="bold"
                android:visibility="gone" />
        </LinearLayout>
    </LinearLayout>

    <LinearLayout
        android:id="@+id/right"
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_marginLeft="16dp"
        android:layout_weight="1"
        android:orientation="vertical">

        <TextView
            android:id="@+id/rhead"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:maxLines="1"
            android:textColor="#FF8A2A"
            android:textSize="10sp"
            android:textStyle="bold" />{rows}
    </LinearLayout>
</LinearLayout>
"""

FILES["app/src/main/res/layout/widget.xml"] = _layout()

FILES["app/src/main/java/lt/ncaa/tracker/WidgetProvider.java"] = r'''package lt.ncaa.tracker;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.View;
import android.widget.RemoteViews;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.Locale;

/** Vakaro žaidėjas + vakaro rezultatai. Rodo tiek rezultatų, kiek telpa pagal valdiklio dydį. */
public class WidgetProvider extends AppWidgetProvider {

    static final String BASE = "https://andriuspanama.github.io/lt-ncaa-tracker/";
    static final String JSON_URL = BASE + "data/widget.json";
    static final int ROWS = 10;
    static final int ROW_DP = 36;      // vienos rezultato eilutės aukštis (dp)

    @Override
    public void onUpdate(final Context context, final AppWidgetManager manager, final int[] ids) {
        final PendingResult pending = goAsync();
        final Context app = context.getApplicationContext();
        new Thread(new Runnable() {
            @Override
            public void run() {
                try {
                    refresh(app, manager, ids);
                } catch (Throwable ignored) {
                } finally {
                    pending.finish();
                }
            }
        }).start();
    }

    @Override
    public void onAppWidgetOptionsChanged(Context context, AppWidgetManager manager, int id, Bundle options) {
        onUpdate(context, manager, new int[]{id});
    }

    static void refresh(Context c, AppWidgetManager m, int[] ids) {
        SharedPreferences sp = c.getSharedPreferences("w", Context.MODE_PRIVATE);
        String json;
        try {
            json = new String(bytes(JSON_URL + "?t=" + System.currentTimeMillis()), "UTF-8");
            sp.edit().putString("json", json).apply();
        } catch (Exception e) {
            json = sp.getString("json", null);   // be interneto – rodome paskutinį žinomą
        }
        JSONObject o = null;
        try {
            if (json != null) o = new JSONObject(json);
        } catch (Exception e) {
            o = null;
        }
        Bitmap photo = null;
        if (o != null) {
            try {
                photo = photo(o.optString("photo"));
            } catch (Exception e) {
                photo = null;
            }
        }
        for (int id : ids) {
            Bundle opt = m.getAppWidgetOptions(id);
            int w = opt == null ? 0 : opt.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_WIDTH, 0);
            int h = opt == null ? 0 : opt.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_HEIGHT, 0);
            m.updateAppWidget(id, build(c, o, photo, w, h));
        }
    }

    static int idOf(Context c, String name) {
        return c.getResources().getIdentifier(name, "id", c.getPackageName());
    }

    static RemoteViews build(Context c, JSONObject o, Bitmap photo, int wdp, int hdp) {
        RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.widget);
        v.setViewVisibility(R.id.right, View.GONE);
        if (o == null) {
            v.setTextViewText(R.id.kicker, "NEPAVYKO ĮKELTI");
            v.setTextViewText(R.id.name, "LT NCAA");
            v.setTextViewText(R.id.meta, "Patikrinkite interneto ryšį");
            v.setViewVisibility(R.id.stats, View.GONE);
            v.setViewVisibility(R.id.tag, View.GONE);
            v.setViewVisibility(R.id.photo, View.GONE);
            v.setOnClickPendingIntent(R.id.root, open(c, BASE + "index.html"));
            return v;
        }
        v.setTextViewText(R.id.kicker, ("Vakaro žaidėjas · " + o.optString("date_lt")).toUpperCase(new Locale("lt")));
        v.setTextViewText(R.id.name, o.optString("name"));
        v.setTextViewText(R.id.meta, o.optString("team") + " · " + o.optString("vs") + " · "
                + o.optString("result") + " " + o.optString("score"));
        v.setViewVisibility(R.id.stats, View.VISIBLE);
        v.setTextViewText(R.id.pts, String.valueOf(o.optInt("pts")));
        v.setTextViewText(R.id.reb, String.valueOf(o.optInt("reb")));
        v.setTextViewText(R.id.ast, String.valueOf(o.optInt("ast")));
        String tag = o.optString("tag");
        if (tag.length() > 0) {
            v.setTextViewText(R.id.tag, tag);
            v.setViewVisibility(R.id.tag, View.VISIBLE);
        } else {
            v.setViewVisibility(R.id.tag, View.GONE);
        }
        if (photo != null) {
            v.setImageViewBitmap(R.id.photo, photo);
            v.setViewVisibility(R.id.photo, View.VISIBLE);
        } else {
            v.setViewVisibility(R.id.photo, View.GONE);
        }

        // --- rezultatai: tiek eilučių, kiek telpa ---
        JSONArray games = o.optJSONArray("games");
        int total = games == null ? 0 : games.length();
        int fit = hdp > 0 ? (hdp - 28 - 22) / ROW_DP : 4;
        int n = Math.max(0, Math.min(Math.min(fit, ROWS), total));
        boolean wide = wdp == 0 || wdp >= 300;
        if (wide && n > 0) {
            v.setViewVisibility(R.id.right, View.VISIBLE);
            v.setTextViewText(R.id.rhead, ("Rezultatai · " + o.optString("date_lt")
                    + (total > n ? " · +" + (total - n) : "")).toUpperCase(new Locale("lt")));
            for (int i = 0; i < ROWS; i++) {
                int row = idOf(c, "r" + i);
                if (i >= n) {
                    v.setViewVisibility(row, View.GONE);
                    continue;
                }
                JSONObject g = games.optJSONObject(i);
                if (g == null) {
                    v.setViewVisibility(row, View.GONE);
                    continue;
                }
                boolean win = "W".equals(g.optString("result"));
                int res = idOf(c, "r" + i + "_res");
                v.setViewVisibility(row, View.VISIBLE);
                v.setTextViewText(res, win ? "W" : "L");
                v.setTextColor(res, Color.parseColor(win ? "#3DDC97" : "#FF6B6B"));
                v.setTextViewText(idOf(c, "r" + i + "_main"), g.optString("team") + " " + g.optString("score") + " "
                        + (g.optBoolean("home") ? "vs " : "@ ") + g.optString("opp"));
                JSONArray pl = g.optJSONArray("players");
                StringBuilder sb = new StringBuilder();
                for (int k = 0; pl != null && k < pl.length(); k++) {
                    if (k > 0) sb.append(" · ");
                    sb.append(pl.optString(k));
                }
                v.setTextViewText(idOf(c, "r" + i + "_pl"), sb.toString());
            }
        }

        String url = o.optString("url");
        v.setOnClickPendingIntent(R.id.root, open(c, url.length() > 0 ? url : BASE + "index.html"));
        return v;
    }

    static PendingIntent open(Context c, String url) {
        Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse(url));
        int flags = PendingIntent.FLAG_UPDATE_CURRENT;
        if (Build.VERSION.SDK_INT >= 23) flags |= PendingIntent.FLAG_IMMUTABLE;
        return PendingIntent.getActivity(c, 0, i, flags);
    }

    static Bitmap photo(String url) throws Exception {
        if (url == null || url.length() == 0) return null;
        byte[] data = bytes(url);
        BitmapFactory.Options bounds = new BitmapFactory.Options();
        bounds.inJustDecodeBounds = true;
        BitmapFactory.decodeByteArray(data, 0, data.length, bounds);
        int sample = 1;
        while (bounds.outHeight / (sample * 2) >= 320) sample *= 2;
        BitmapFactory.Options opts = new BitmapFactory.Options();
        opts.inSampleSize = sample;
        Bitmap b = BitmapFactory.decodeByteArray(data, 0, data.length, opts);
        if (b == null) return null;
        float s = 220f / b.getHeight();                    // RemoteViews riboja paveikslo dydį
        return Bitmap.createScaledBitmap(b, Math.max(1, Math.round(b.getWidth() * s)), 220, true);
    }

    static byte[] bytes(String u) throws Exception {
        HttpURLConnection con = (HttpURLConnection) new URL(u).openConnection();
        con.setConnectTimeout(10000);
        con.setReadTimeout(15000);
        con.setRequestProperty("User-Agent", "LT-NCAA-widget");
        try {
            InputStream in = con.getInputStream();
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buf = new byte[8192];
            int n;
            while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
            in.close();
            return out.toByteArray();
        } finally {
            con.disconnect();
        }
    }
}
'''

FILES["app/src/main/java/lt/ncaa/tracker/MainActivity.java"] = r'''package lt.ncaa.tracker;

import android.app.Activity;
import android.appwidget.AppWidgetManager;
import android.content.ComponentName;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;

public class MainActivity extends Activity {

    private int dp(int v) {
        return Math.round(v * getResources().getDisplayMetrics().density);
    }

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setGravity(Gravity.CENTER_HORIZONTAL);
        root.setBackgroundColor(Color.parseColor("#0A0D16"));
        root.setPadding(dp(24), dp(64), dp(24), dp(24));

        TextView title = new TextView(this);
        title.setText("LT NCAA Tracker");
        title.setTextColor(Color.parseColor("#F4EFE6"));
        title.setTextSize(26);
        root.addView(title);

        TextView info = new TextView(this);
        info.setText("Valdiklis rodo vakaro geriausią lietuvį. Duomenys atsinaujina maždaug kas pusvalandį.");
        info.setTextColor(Color.parseColor("#9AA3B5"));
        info.setTextSize(15);
        info.setPadding(0, dp(12), 0, dp(24));
        root.addView(info);

        Button add = new Button(this);
        add.setText("Pridėti valdiklį");
        add.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                addWidget();
            }
        });
        root.addView(add);

        Button open = new Button(this);
        open.setText("Atidaryti svetainę");
        open.setOnClickListener(new View.OnClickListener() {
            @Override
            public void onClick(View v) {
                startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(WidgetProvider.BASE + "index.html")));
            }
        });
        root.addView(open);

        setContentView(root);
    }

    private void addWidget() {
        AppWidgetManager m = AppWidgetManager.getInstance(this);
        if (Build.VERSION.SDK_INT >= 26 && m.isRequestPinAppWidgetSupported()) {
            m.requestPinAppWidget(new ComponentName(this, WidgetProvider.class), null, null);
        } else {
            Toast.makeText(this, "Ilgai palaikykite pagrindinį ekraną → Valdikliai → LT NCAA", Toast.LENGTH_LONG).show();
        }
    }
}
'''

if __name__ == "__main__":
    for path, text in FILES.items():
        full = os.path.join("apk", "android", path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    print("Android projektas sukurtas:", len(FILES), "failai")
