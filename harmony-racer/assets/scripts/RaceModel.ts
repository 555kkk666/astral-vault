const GATES = [
    { alongX: false, direction: -1, side: 1 },
    { alongX: true, direction: -1, side: -1 },
    { alongX: false, direction: 1, side: -1 },
    { alongX: true, direction: 1, side: 1 },
] as const;

function twoDigits(value: number): string {
    return value < 10 ? '0' + value : String(value);
}

export function formatTime(seconds: number): string {
    const value = Math.floor(seconds * 100 + 1e-6);
    return twoDigits(Math.floor(value / 6000)) + ':'
        + twoDigits(Math.floor(value / 100) % 60) + '.'
        + twoDigits(value % 100);
}

export class RaceModel {
    phase: 'ready' | 'running' | 'paused' | 'finished' = 'ready';
    total = 0;
    private lapStart = 0;
    private gate = 0;
    readonly laps: number[] = [];

    get lapTime(): number {
        return this.total - this.lapStart;
    }

    restart(): void {
        this.total = 0;
        this.lapStart = 0;
        this.gate = 0;
        this.laps.length = 0;
        this.phase = 'running';
    }

    step(dt: number, fromX: number, fromZ: number, x: number, z: number): void {
        this.total += dt;
        const crosses = (index: number, reverse: boolean): boolean => {
            const gate = GATES[index];
            const direction = gate.direction * (reverse ? -1 : 1);
            const before = gate.alongX ? fromX : fromZ;
            const after = gate.alongX ? x : z;
            if (before * direction > 0 || after * direction <= 0) return false;
            const fraction = -before / (after - before);
            const sideBefore = gate.alongX ? fromZ : fromX;
            const sideAfter = gate.alongX ? z : x;
            return (sideBefore + (sideAfter - sideBefore) * fraction) * gate.side > 0;
        };

        if (crosses(this.gate, false)) {
            this.gate += 1;
            if (this.gate === GATES.length) {
                this.gate = 0;
                this.laps.push(this.lapTime);
                if (this.laps.length === 3) this.phase = 'finished';
                else this.lapStart = this.total;
            }
        } else if (this.gate > 0 && crosses(this.gate - 1, true)) {
            this.gate -= 1;
        }
    }
}
