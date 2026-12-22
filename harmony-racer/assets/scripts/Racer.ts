import {
    _decorator, Camera, Canvas, Color, Component, EventTouch, Game, game,
    Label, Layers, Material, Mesh, MeshRenderer, Node, primitives, UITransform,
    utils, Vec3, view, Widget,
} from 'cc';
import { DriveModel } from './DriveModel';
import { formatTime, RaceModel } from './RaceModel';

const { ccclass } = _decorator;
const STEP = 1 / 120;
type Action = 'left' | 'right' | 'go';

@ccclass('Racer')
export class Racer extends Component {
    private readonly drive = new DriveModel();
    private readonly race = new RaceModel();
    private readonly touches: Record<Action, Set<number>> = {
        left: new Set(), right: new Set(), go: new Set(),
    };
    private readonly cameraPosition = new Vec3();
    private readonly cameraTarget = new Vec3();
    private readonly desiredPosition = new Vec3();
    private readonly desiredTarget = new Vec3();
    private hudTransform!: UITransform;
    private car!: Node;
    private camera!: Node;
    private speedLabel!: Label;
    private lapLabel!: Label;
    private timerLabel!: Label;
    private resultLabel!: Label;
    private controls!: Node;
    private actions!: Node;
    private ready!: Node;
    private pause!: Node;
    private result!: Node;
    private mesh!: Mesh;
    private readonly materials: Material[] = [];
    private accumulated = 0;

    onLoad(): void {
        this.createWorld();
        this.createHud();
        this.updatePanels();
        this.updateHud();
        this.placeCar();
        this.follow(1);
        game.on(Game.EVENT_HIDE, this.pauseRace, this);
    }

    onDestroy(): void {
        game.off(Game.EVENT_HIDE, this.pauseRace, this);
        view.off('design-resolution-changed', this.resizeHud, this);
        for (const material of this.materials) material.destroy();
        this.mesh?.destroy();
    }

    update(dt: number): void {
        if (this.race.phase !== 'running') return;
        this.accumulated += Math.min(dt, STEP * 12);
        const steering = Number(this.touches.left.size > 0) - Number(this.touches.right.size > 0);

        while (this.accumulated >= STEP && this.race.phase === 'running') {
            const x = this.drive.x;
            const z = this.drive.z;
            this.drive.step(STEP, steering, this.touches.go.size > 0);
            this.race.step(STEP, x, z, this.drive.x, this.drive.z);
            this.accumulated -= STEP;
        }

        if (this.race.laps.length === 3) {
            this.drive.speed = 0;
            this.clearTouches();
            this.resultLabel.string = [
                'FINISH',
                'Total  ' + formatTime(this.race.total),
                'Best  ' + formatTime(Math.min(...this.race.laps)),
                ...this.race.laps.map((time, i) => 'Lap ' + (i + 1) + '  ' + formatTime(time)),
            ].join('\n');
            this.updatePanels();
        }

        this.placeCar();
        this.updateHud();
    }

    lateUpdate(dt: number): void {
        if (this.camera && this.race.phase !== 'paused') this.follow(1 - Math.exp(-8 * dt));
    }

    private createWorld(): void {
        this.mesh = utils.createMesh(primitives.box());
        const road = this.material(new Color(53, 62, 78));
        const grass = this.material(new Color(41, 102, 77));
        const wall = this.material(new Color(222, 229, 237));
        const paint = this.material(new Color(240, 69, 72));
        const glass = this.material(new Color(31, 43, 62));
        const line = this.material(new Color(254, 205, 85));
        const track = this.child(this.node, 'Track');
        this.box(track, 'Road', 0, -0.15, 0, 61, 0.3, 45, road);
        this.box(track, 'Infield', 0, 0.04, 0, 40, 0.08, 24, grass);
        this.box(track, 'Finish', 0, 0.01, 17, 0.25, 0.02, 10, line);
        for (const side of [-1, 1]) {
            this.box(track, 'Outer X', side * 30.25, 0.4, 0, 0.5, 0.8, 44, wall);
            this.box(track, 'Outer Z', 0, 0.4, side * 22.25, 61, 0.8, 0.5, wall);
            this.box(track, 'Inner X', side * 19.75, 0.4, 0, 0.5, 0.8, 23, wall);
            this.box(track, 'Inner Z', 0, 0.4, side * 11.75, 40, 0.8, 0.5, wall);
        }
        this.car = this.child(this.node, 'Car');
        this.box(this.car, 'Body', 0, 0, 0, 1.2, 0.9, 2.4, paint);
        this.box(this.car, 'Cabin', 0, 0.5, -0.2, 0.9, 0.35, 1.1, glass);
        this.box(this.car, 'Nose', 0, 0.46, 0.75, 0.8, 0.08, 0.4, line);

        this.camera = this.child(this.node, 'Chase Camera');
        const camera = this.camera.addComponent(Camera);
        camera.visibility = Layers.Enum.DEFAULT;
        camera.clearColor = new Color(116, 166, 200);
        camera.fov = 60;
    }

    private createHud(): void {
        const root = this.child(this.node, 'Canvas', true);
        this.hudTransform = root.addComponent(UITransform);
        this.resizeHud();
        view.on('design-resolution-changed', this.resizeHud, this);
        const uiCamera = this.child(root, 'HUD Camera', true).addComponent(Camera);
        uiCamera.projection = Camera.ProjectionType.ORTHO;
        uiCamera.clearFlags = Camera.ClearFlag.DEPTH_ONLY;
        uiCamera.visibility = Layers.Enum.UI_2D;
        uiCamera.priority = 10;
        root.addComponent(Canvas).cameraComponent = uiCamera;

        this.lapLabel = this.label(root, 'Lap', '', 28, 300, 54);
        this.anchor(this.lapLabel.node, 'left', 'top', 25, 20);
        this.timerLabel = this.label(root, 'Timer', '', 28, 300, 54);
        this.anchor(this.timerLabel.node, 'left', 'top', 25, 65);
        this.speedLabel = this.label(root, 'Speed', '', 38, 240, 56);
        this.anchor(this.speedLabel.node, null, 'top', 0, 20);

        this.controls = this.group(root, 'Controls');
        this.hold(this.controls, 'LEFT', 'left', 'left', 40);
        this.hold(this.controls, 'RIGHT', 'right', 'left', 222);
        this.hold(this.controls, 'GO', 'go', 'right', 40);

        this.actions = this.group(root, 'Running');
        const pause = this.command(this.actions, 'PAUSE', this.pauseRace);
        const restart = this.command(this.actions, 'RESTART', this.restart);
        this.anchor(pause, 'right', 'top', 25, 20);
        this.anchor(restart, 'right', 'top', 25, 90);

        this.ready = this.group(root, 'Ready');
        this.label(this.ready, 'Title', 'HARMONY RACER', 54, 640, 74).node.setPosition(0, 125);
        this.command(this.ready, 'START', this.restart);

        this.pause = this.group(root, 'Paused');
        this.label(this.pause, 'Title', 'PAUSED', 52, 400, 74).node.setPosition(0, 125);
        this.command(this.pause, 'RESUME', this.resume);
        this.command(this.pause, 'RESTART', this.restart).setPosition(0, -88);

        this.result = this.group(root, 'Results');
        this.resultLabel = this.label(this.result, 'Summary', '', 36, 540, 310);
        this.resultLabel.lineHeight = 46;
        this.resultLabel.node.setPosition(0, 75);
        this.command(this.result, 'RESTART', this.restart).setPosition(0, -155);
    }

    private resizeHud(): void {
        this.hudTransform.setContentSize(view.getVisibleSize());
    }

    private readonly restart = (): void => {
        this.clearTouches();
        this.drive.reset();
        this.race.restart();
        this.accumulated = 0;
        this.placeCar();
        this.follow(1);
        this.updatePanels();
        this.updateHud();
    };

    private readonly pauseRace = (): void => {
        this.clearTouches();
        if (this.race.phase === 'running') {
            this.race.phase = 'paused';
            this.updatePanels();
        }
    };

    private readonly resume = (): void => {
        if (this.race.phase === 'paused') {
            this.race.phase = 'running';
            this.updatePanels();
        }
    };

    private updatePanels(): void {
        const phase = this.race.phase;
        this.controls.active = phase === 'running';
        this.actions.active = phase === 'running';
        this.ready.active = phase === 'ready';
        this.pause.active = phase === 'paused';
        this.result.active = phase === 'finished';
    }

    private updateHud(): void {
        this.text(this.speedLabel, Math.round(this.drive.speed * 3.6) + ' km/h');
        this.text(this.lapLabel, 'LAPS  ' + this.race.laps.length + ' / 3');
        this.text(this.timerLabel, 'LAP  ' + formatTime(this.race.lapTime));
    }

    private text(label: Label, text: string): void {
        if (label.string !== text) label.string = text;
    }

    private clearTouches(): void {
        this.touches.left.clear();
        this.touches.right.clear();
        this.touches.go.clear();
    }

    private placeCar(): void {
        this.car.setPosition(this.drive.x, 0.45, this.drive.z);
        this.car.setRotationFromEuler(0, this.drive.yaw * 180 / Math.PI, 0);
    }

    private follow(blend: number): void {
        const x = Math.sin(this.drive.yaw);
        const z = Math.cos(this.drive.yaw);
        this.desiredPosition.set(this.drive.x - x * 5.5, 3.95, this.drive.z - z * 5.5);
        this.desiredTarget.set(this.drive.x + x * 3, 1.05, this.drive.z + z * 3);
        Vec3.lerp(this.cameraPosition, this.cameraPosition, this.desiredPosition, blend);
        Vec3.lerp(this.cameraTarget, this.cameraTarget, this.desiredTarget, blend);
        this.camera.setPosition(this.cameraPosition);
        this.camera.lookAt(this.cameraTarget);
    }

    private child(parent: Node, name: string, ui = false): Node {
        const node = new Node(name);
        if (ui) node.layer = Layers.Enum.UI_2D;
        parent.addChild(node);
        return node;
    }

    private material(color: Color): Material {
        const material = new Material();
        material.initialize({ effectName: 'builtin-unlit' });
        material.setProperty('mainColor', color);
        this.materials.push(material);
        return material;
    }

    private box(parent: Node, name: string, x: number, y: number, z: number, sx: number, sy: number, sz: number, material: Material): void {
        const node = this.child(parent, name);
        node.setPosition(x, y, z);
        node.setScale(sx, sy, sz);
        const renderer = node.addComponent(MeshRenderer);
        renderer.mesh = this.mesh;
        renderer.setMaterial(material, 0);
    }

    private group(parent: Node, name: string): Node {
        const node = this.child(parent, name, true);
        node.addComponent(UITransform);
        const widget = node.addComponent(Widget);
        widget.isAlignLeft = widget.isAlignRight = widget.isAlignTop = widget.isAlignBottom = true;
        return node;
    }

    private label(parent: Node, name: string, text: string, size: number, width: number, height: number): Label {
        const node = this.child(parent, name, true);
        const transform = node.addComponent(UITransform);
        transform.setContentSize(width, height);
        const label = node.addComponent(Label);
        label.fontSize = size;
        label.lineHeight = size + 7;
        label.overflow = Label.Overflow.CLAMP;
        label.horizontalAlign = Label.HorizontalAlign.CENTER;
        label.verticalAlign = Label.VerticalAlign.CENTER;
        label.string = text;
        return label;
    }

    private anchor(node: Node, side: 'left' | 'right' | null, vertical: 'top' | 'bottom', x: number, y: number): void {
        const widget = node.addComponent(Widget);
        if (side === 'left') { widget.isAlignLeft = true; widget.left = x; }
        if (side === 'right') { widget.isAlignRight = true; widget.right = x; }
        if (side === null) widget.isAlignHorizontalCenter = true;
        if (vertical === 'top') { widget.isAlignTop = true; widget.top = y; }
        if (vertical === 'bottom') { widget.isAlignBottom = true; widget.bottom = y; }
    }

    private command(parent: Node, text: string, handler: () => void): Node {
        const label = this.label(parent, text, '[ ' + text + ' ]', 32, 205, 64);
        label.color = new Color(255, 220, 114);
        label.node.on(Node.EventType.TOUCH_END, handler);
        return label.node;
    }

    private hold(parent: Node, text: string, action: Action, side: 'left' | 'right', margin: number): void {
        const label = this.label(parent, text, '[ ' + text + ' ]', 36, 165, 105);
        this.anchor(label.node, side, 'bottom', margin, 36);
        const held = this.touches[action];
        const release = (event: EventTouch): void => {
            const id = event.getID();
            if (id != null) held.delete(id);
        };
        label.node.on(Node.EventType.TOUCH_START, (event: EventTouch) => {
            const id = event.getID();
            if (id != null) held.add(id);
        });
        label.node.on(Node.EventType.TOUCH_END, release);
        label.node.on(Node.EventType.TOUCH_CANCEL, release);
    }
}
