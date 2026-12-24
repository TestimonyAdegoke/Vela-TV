package tv.vela.app;

import android.content.ComponentName;
import android.content.Context;
import android.media.MediaMetadata;
import android.media.session.MediaController;
import android.media.session.MediaSessionManager;
import android.media.session.PlaybackState;
import android.provider.Settings;
import android.service.notification.NotificationListenerService;

/** Reads the title of what an app is playing. Android gives this only to an app with "notification access", which is why this service exists.
    It has no code for notifications and asks Android not to send it any (see the manifest). */
public final class Titles extends NotificationListenerService {
    record Now(MediaController player, String title, String by, boolean playing) { }

    static boolean allowed(Context c) {
        String s = Settings.Secure.getString(c.getContentResolver(), "enabled_notification_listeners"); if (s == null) return false; ComponentName me = new ComponentName(c, Titles.class);
        for (String x : s.split(":")) if (me.equals(ComponentName.unflattenFromString(x))) return true; return false;
    }
    /** What this app is playing, or null if it does not say. */
    static Now now(Context c, String pkg) {
        try {
            Now best = null;
            for (MediaController m : c.getSystemService(MediaSessionManager.class).getActiveSessions(new ComponentName(c, Titles.class))) {
                if (!pkg.equals(m.getPackageName())) continue; MediaMetadata d = m.getMetadata(); PlaybackState s = m.getPlaybackState(); int n = s == null ? 0 : s.getState();
                String t = first(d, MediaMetadata.METADATA_KEY_DISPLAY_TITLE, MediaMetadata.METADATA_KEY_TITLE), by = first(d, MediaMetadata.METADATA_KEY_ARTIST, MediaMetadata.METADATA_KEY_DISPLAY_SUBTITLE, MediaMetadata.METADATA_KEY_AUTHOR, MediaMetadata.METADATA_KEY_ALBUM_ARTIST);
                Now x = new Now(m, t, by, n == PlaybackState.STATE_PLAYING || n == PlaybackState.STATE_BUFFERING); if (best == null || x.playing && !best.playing) best = x;
            }
            return best;
        } catch (SecurityException e) { return null; } // not allowed, or no longer
    }
    private static String first(MediaMetadata d, String... keys) {
        if (d != null) for (String k : keys) { CharSequence x = d.getText(k); String s = x == null ? "" : x.toString().replaceAll("\\p{Cntrl}+", " ").trim(); if (!s.isEmpty()) return s.length() > 200 ? s.substring(0, 200).trim() : s; } return "";
    }
}
