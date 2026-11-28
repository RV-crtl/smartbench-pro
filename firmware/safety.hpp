#pragma once
#include <cstdint>
// Pure policy; the independent hardware latch remains the primary protection.
struct RearmPolicy {
    bool saw_open=false, token=false;
    uint64_t issued=0;
    void observe(bool arm_closed) { if (!arm_closed) { saw_open=true; token=false; } }
    void invalidate() { saw_open=false; token=false; }
    bool acknowledge(bool arm_closed, bool healthy, bool disarmed, uint64_t now) {
        if (!saw_open || !arm_closed || !healthy || !disarmed) return false;
        token=true; issued=now; return true;
    }
    bool consume(bool arm_closed, bool healthy, uint64_t now) {
        const bool ok=token && saw_open && arm_closed && healthy && now>=issued && now-issued<=5000000;
        invalidate(); return ok;
    }
};
