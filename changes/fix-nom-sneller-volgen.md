### Zero on the meter: react at once when the grid gets clearly worse
- After a power command ZEPHYR waits until the set has reached it. When the house load changed clearly in that time (for example a large load that switched off, so the battery fed the grid), it kept waiting although it was meant to react. It now corrects at once, by the smallest correction that is certain, so the set's own ramp is never corrected twice.
- The *Battery* tab refreshes the sets every 3 seconds instead of 10, so the power asked of a set follows more closely on the screen.
