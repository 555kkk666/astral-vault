export const START_Z = 17;
const RADIUS = 1.35;

function clip(start: number, end: number, across: number, outer: number, inner: number, crossInner: number): number {
    const limited = Math.max(-outer + RADIUS, Math.min(outer - RADIUS, end));
    if (Math.abs(across) >= crossInner + RADIUS) return limited;
    const boundary = inner + RADIUS;
    return start < 0 ? Math.min(limited, -boundary) : Math.max(limited, boundary);
}

export class DriveModel {
    x = 0;
    z = START_Z;
    yaw = Math.PI / 2;
    speed = 0;

    reset(): void {
        this.x = 0;
        this.z = START_Z;
        this.yaw = Math.PI / 2;
        this.speed = 0;
    }

    step(dt: number, steering: number, throttle: boolean): void {
        this.speed = Math.max(0, Math.min(15, this.speed + (throttle ? 7 : -4) * dt));
        this.yaw += steering * 2.8 * Math.min(1, this.speed / 3) * dt;
        const distance = this.speed * dt;
        const targetX = this.x + Math.sin(this.yaw) * distance;
        const targetZ = this.z + Math.cos(this.yaw) * distance;
        this.x = clip(this.x, targetX, this.z, 30, 20, 12);
        this.z = clip(this.z, targetZ, this.x, 22, 12, 20);
        if (this.x !== targetX || this.z !== targetZ) this.speed *= 0.55;
    }
}
