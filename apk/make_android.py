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

    signingConfigs {
        release {                                    // visada tas pats raktas – naujas APK atsinaujina ant seno
            storeFile file('release.p12')
            storePassword 'ltncaa123'
            keyAlias 'ltncaa'
            keyPassword 'ltncaa123'
            storeType 'pkcs12'
        }
    }

    buildTypes {
        release {
            minifyEnabled false
            signingConfig signingConfigs.release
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
    <gradient android:startColor="#12395A" android:endColor="#060910" android:angle="315" />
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
    for i in range(12):
        rows += f"""
        <LinearLayout
            android:id="@+id/r{i}"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="6dp"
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
                    android:textSize="12sp"
                    android:textStyle="bold" />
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
                    android:layout_marginRight="18dp"
                    android:orientation="vertical">
                    <TextView
                        android:id="@+id/{i}"
                        android:layout_width="wrap_content"
                        android:layout_height="wrap_content"
                        android:textColor="#FFFFFF"
                        android:textSize="30sp"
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
    android:orientation="vertical"
    android:padding="12dp">

    <LinearLayout
        android:id="@+id/hdr"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginBottom="8dp"
        android:orientation="horizontal">
        <TextView
            android:id="@+id/brand"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:maxLines="1"
            android:text="LT NCAA · VAKARO APŽVALGA"
            android:textColor="#FF8A2A"
            android:textSize="11sp"
            android:textStyle="bold" />
        <TextView
            android:id="@+id/hdate"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:maxLines="1"
            android:textColor="#9AA3B5"
            android:textSize="10sp" />
    </LinearLayout>

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1"
        android:orientation="horizontal">

        <LinearLayout
            android:id="@+id/left"
            android:layout_width="0dp"
            android:layout_height="match_parent"
            android:layout_weight="1"
            android:background="@drawable/card_bg"
            android:gravity="center_vertical"
            android:orientation="horizontal"
            android:padding="12dp">

            <ImageView
                android:id="@+id/photo"
                android:layout_width="92dp"
                android:layout_height="112dp"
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
                    android:textColor="#FFFFFF"
                    android:textSize="22sp"
                    android:textStyle="bold" />

                <TextView
                    android:id="@+id/resline"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:ellipsize="end"
                    android:maxLines="1"
                    android:textSize="13sp"
                    android:textStyle="bold" />

                <TextView
                    android:id="@+id/opp"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:ellipsize="end"
                    android:maxLines="1"
                    android:textColor="#9AA3B5"
                    android:textSize="11sp" />

                <ImageView
                    android:id="@+id/accent"
                    android:layout_width="40dp"
                    android:layout_height="3dp"
                    android:layout_marginTop="6dp" />

                <LinearLayout
                    android:id="@+id/stats"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="4dp"
                    android:orientation="horizontal">{stat("pts", "taškai")}{stat("reb", "atkovoti")}{stat("ast", "perdavimai")}
                </LinearLayout>

                <TextView
                    android:id="@+id/extra"
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:ellipsize="end"
                    android:maxLines="1"
                    android:textColor="#C9D1E0"
                    android:textSize="11sp" />

                <TextView
                    android:id="@+id/tag"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="6dp"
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
            android:layout_height="match_parent"
            android:layout_marginLeft="10dp"
            android:layout_weight="1"
            android:background="@drawable/card_bg"
            android:orientation="vertical"
            android:padding="12dp">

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
</LinearLayout>
"""

FILES["app/src/main/res/layout/widget.xml"] = _layout()

FILES["app/src/main/res/drawable/card_bg.xml"] = r"""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#18FFFFFF" />
    <corners android:radius="16dp" />
    <stroke android:width="1dp" android:color="#14FFFFFF" />
</shape>
"""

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
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/** Vakaro apžvalga: kairėje geriausias žaidėjas, dešinėje rezultatai ir artimiausios rungtynės (tiek, kiek telpa). */
public class WidgetProvider extends AppWidgetProvider {

    static final String BASE = "https://andriuspanama.github.io/lt-ncaa-tracker/";
    static final String JSON_URL = BASE + "data/widget.json";
    static final int ROWS = 12;
    static final int ROW_DP = 34;      // vienos eilutės aukštis (dp)
    static final int GREEN = Color.parseColor("#3DDC97");
    static final int RED = Color.parseColor("#FF6B6B");
    static final int ORANGE = Color.parseColor("#FF8A2A");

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

    static int teamColor(String hex, int fallback) {
        try {
            if (hex != null && hex.length() == 6) return Color.parseColor("#" + hex);
        } catch (Exception ignored) {
        }
        return fallback;
    }

    static RemoteViews build(Context c, JSONObject o, Bitmap photo, int wdp, int hdp) {
        RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.widget);
        v.setViewVisibility(R.id.right, View.GONE);
        if (o == null) {
            v.setTextViewText(R.id.kicker, "NEPAVYKO ĮKELTI");
            v.setTextViewText(R.id.name, "LT NCAA");
            v.setTextViewText(R.id.resline, "Patikrinkite interneto ryšį");
            v.setTextColor(R.id.resline, Color.parseColor("#9AA3B5"));
            v.setViewVisibility(R.id.stats, View.GONE);
            v.setViewVisibility(R.id.tag, View.GONE);
            v.setViewVisibility(R.id.extra, View.GONE);
            v.setViewVisibility(R.id.accent, View.GONE);
            v.setViewVisibility(R.id.photo, View.GONE);
            v.setOnClickPendingIntent(R.id.root, open(c, BASE + "index.html"));
            return v;
        }
        boolean compact = hdp > 0 && hdp < 150;          // mažas valdiklis – tik svarbiausia
        boolean showHdr = !(hdp > 0 && hdp < 130);
        int color = teamColor(o.optString("color"), ORANGE);
        String stamp = new SimpleDateFormat("HH:mm", Locale.getDefault()).format(new Date());

        v.setViewVisibility(R.id.hdr, showHdr ? View.VISIBLE : View.GONE);
        v.setTextViewText(R.id.hdate, o.optString("date_lt") + " · atnaujinta " + stamp);

        v.setTextViewText(R.id.kicker, "VAKARO ŽAIDĖJAS");
        v.setTextViewText(R.id.name, o.optString("name"));
        boolean win = "W".equals(o.optString("result"));
        v.setTextViewText(R.id.resline, o.optString("team") + " · " + o.optString("result") + " " + o.optString("score"));
        v.setTextColor(R.id.resline, win ? GREEN : RED);
        v.setTextViewText(R.id.opp, o.optString("vs"));
        v.setViewVisibility(R.id.opp, compact ? View.GONE : View.VISIBLE);
        v.setViewVisibility(R.id.accent, compact ? View.GONE : View.VISIBLE);
        v.setInt(R.id.accent, "setBackgroundColor", color);
        v.setViewVisibility(R.id.stats, View.VISIBLE);
        v.setTextViewText(R.id.pts, String.valueOf(o.optInt("pts")));
        v.setTextViewText(R.id.reb, String.valueOf(o.optInt("reb")));
        v.setTextViewText(R.id.ast, String.valueOf(o.optInt("ast")));

        StringBuilder ex = new StringBuilder(o.optString("fg") + " metimai");
        if (o.optInt("stl") > 0) ex.append(" · ").append(o.optInt("stl")).append(" perim.");
        if (o.optInt("blk") > 0) ex.append(" · ").append(o.optInt("blk")).append(" blok.");
        if (o.optInt("min") > 0) ex.append(" · ").append(o.optInt("min")).append(" min.");
        v.setTextViewText(R.id.extra, ex.toString());
        v.setViewVisibility(R.id.extra, compact ? View.GONE : View.VISIBLE);

        String tag = o.optString("tag");
        if (tag.length() > 0 && !compact) {
            v.setTextViewText(R.id.tag, tag);
            v.setViewVisibility(R.id.tag, View.VISIBLE);
        } else {
            v.setViewVisibility(R.id.tag, View.GONE);
        }
        if (photo != null) {
            v.setImageViewBitmap(R.id.photo, photo);
            v.setInt(R.id.photo, "setBackgroundColor", (color & 0x00FFFFFF) | 0x66000000);   // komandos spalvos fonas
            v.setViewVisibility(R.id.photo, View.VISIBLE);
        } else {
            v.setViewVisibility(R.id.photo, View.GONE);
        }

        // --- dešinė: rezultatai, tada artimiausios rungtynės – tiek, kiek telpa ---
        JSONArray games = o.optJSONArray("games");
        JSONArray next = o.optJSONArray("upcoming");
        int total = games == null ? 0 : games.length();
        int nextTotal = next == null ? 0 : next.length();
        int body = hdp - 24 - (showHdr ? 22 : 0) - 24 - 18;       // aukštis eilutėms
        int slots = hdp > 0 ? Math.max(0, body / ROW_DP) : 5;
        slots = Math.min(slots, ROWS);
        boolean wide = wdp == 0 || wdp >= 300;
        int shownGames = Math.min(total, slots);
        int shownNext = total <= slots ? Math.min(nextTotal, slots - shownGames) : 0;
        if (wide && shownGames + shownNext > 0) {
            v.setViewVisibility(R.id.right, View.VISIBLE);
            String head = "REZULTATAI" + (shownNext > 0 ? " · ARTIMIAUSIOS" : "")
                    + (total > shownGames ? " · +" + (total - shownGames) : "");
            v.setTextViewText(R.id.rhead, head);
            for (int i = 0; i < ROWS; i++) {
                int row = idOf(c, "r" + i);
                int res = idOf(c, "r" + i + "_res");
                int main = idOf(c, "r" + i + "_main");
                int pl = idOf(c, "r" + i + "_pl");
                if (i < shownGames) {
                    JSONObject g = games.optJSONObject(i);
                    if (g == null) {
                        v.setViewVisibility(row, View.GONE);
                        continue;
                    }
                    boolean w = "W".equals(g.optString("result"));
                    v.setViewVisibility(row, View.VISIBLE);
                    v.setTextViewText(res, w ? "W" : "L");
                    v.setTextColor(res, w ? GREEN : RED);
                    v.setTextColor(main, Color.parseColor("#F4EFE6"));
                    v.setTextViewText(main, g.optString("team") + " " + g.optString("score") + " "
                            + (g.optBoolean("home") ? "vs " : "@ ") + g.optString("opp"));
                    v.setTextViewText(pl, join(g.optJSONArray("players"), " · "));
                } else if (i < shownGames + shownNext) {
                    JSONObject g = next.optJSONObject(i - shownGames);
                    if (g == null) {
                        v.setViewVisibility(row, View.GONE);
                        continue;
                    }
                    v.setViewVisibility(row, View.VISIBLE);
                    v.setTextViewText(res, "›");
                    v.setTextColor(res, ORANGE);
                    v.setTextColor(main, Color.parseColor("#C9D1E0"));
                    v.setTextViewText(main, g.optString("team") + (g.optBoolean("home") ? " vs " : " @ ") + g.optString("opp"));
                    v.setTextViewText(pl, g.optString("when") + " · " + join(g.optJSONArray("players"), ", "));
                } else {
                    v.setViewVisibility(row, View.GONE);
                }
            }
        }

        String url = o.optString("url");
        v.setOnClickPendingIntent(R.id.root, open(c, url.length() > 0 ? url : BASE + "index.html"));
        return v;
    }

    static String join(JSONArray a, String sep) {
        StringBuilder sb = new StringBuilder();
        for (int k = 0; a != null && k < a.length(); k++) {
            if (k > 0) sb.append(sep);
            sb.append(a.optString(k));
        }
        return sb.toString();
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
        float s = 240f / b.getHeight();                    // RemoteViews riboja paveikslo dydį
        return Bitmap.createScaledBitmap(b, Math.max(1, Math.round(b.getWidth() * s)), 240, true);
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

# Parašo raktas (PKCS12). Jis viešas repozitorijoje – skirtas tik tam, kad kiekvienas APK būtų pasirašytas tuo pačiu raktu.
KEYSTORE_B64 = (
    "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"
    "HKfRAgInEA=="
)

if __name__ == "__main__":
    for path, text in FILES.items():
        full = os.path.join("apk", "android", path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    import base64
    with open(os.path.join("apk", "android", "app", "release.p12"), "wb") as f:
        f.write(base64.b64decode(KEYSTORE_B64))
    print("Android projektas sukurtas:", len(FILES), "failai")
