package tv.vela.app;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/** Adds up what a child watches: one item for each show, until something else has played for half an hour. No Android code, so it can be tested on any computer. */
final class Watch {
    static final long AGAIN = 1800_000; private static final int MOST = 300;
    static final class Item {
        String id = UUID.randomUUID().toString(), kid, app, title, by; long at, last, ms, sent = -1; boolean held;
        long seconds() { return ms / 1000; }
        /** What is sent changes when time is added or it gets stopped. Fleeting items, such as previews while browsing, are left out. */
        long stamp() { return seconds() * 2 + (held ? 1 : 0); }
        boolean due() { return stamp() != sent && (held || seconds() >= (title.isEmpty() ? 60 : 10)); }
    }
    final List<Item> items = new ArrayList<>();

    Item tick(String kid, String app, String title, String by, long now, long ms, boolean held) {
        Item i = null;
        for (int n = items.size() - 1; n >= 0 && i == null; n--) { Item x = items.get(n); if (now - x.last < AGAIN && x.kid.equals(kid) && x.app.equals(app) && x.title.equals(title) && x.by.equals(by)) i = x; }
        if (i == null) { i = new Item(); i.kid = kid; i.app = app; i.title = title; i.by = by; i.at = now; items.add(i); }
        i.last = now; i.ms += ms; i.held |= held; items.removeIf(x -> now - x.last > AGAIN && !x.due()); while (items.size() > MOST) items.remove(0); return i;
    }
    List<Item> due() { List<Item> l = new ArrayList<>(); for (Item i : items) if (i.due() && l.size() < 60) l.add(i); return l; }
}
