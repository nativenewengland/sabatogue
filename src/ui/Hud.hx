package ui;

class Hud extends dn.Process {
	public var game(get,never) : Game; inline function get_game() return Game.ME;
	public var fx(get,never) : Fx; inline function get_fx() return Game.ME.fx;
	public var level(get,never) : Level; inline function get_level() return Game.ME.level;

	var flow : h2d.Flow;
	var panel : h2d.Bitmap;
	var objective : h2d.Text;
	var invalidated = true;

	public function new() {
		super(Game.ME);

		createRootInLayers(game.root, Const.DP_UI);

		flow = new h2d.Flow(root);
		flow.horizontalSpacing = 0;
		flow.blendMode = Add;
		flow.verticalAlign = Middle;
		flow.y = -5;
		panel = new h2d.Bitmap(h2d.Tile.fromColor(0x100e24, 1, 1, 0.9), root);
		objective = new h2d.Text(Assets.fontPixel, root);
		objective.textColor = 0xffdc71;
	}

	override function onResize() {
		super.onResize();
		invalidate();
	}

	public inline function invalidate() invalidated = true;

	function render() {
		flow.removeChildren();
		var gold = game.hero.hasPermaItem(GoldKey);
		var silver = game.hero.hasPermaItem(SilverKey);
		if( gold ) Assets.tiles.h_get("GoldKey", flow);
		if( silver ) Assets.tiles.h_get("SilverKey", flow);

		var hint = gold && silver ? level.data.getStr("bothHint") : "";
		if( hint=="" )
			hint = level.data.getStr(gold ? "goldHint" : silver ? "silverHint" : "briefing");
		panel.visible = objective.visible = hint!="";
		if( hint=="" )
			return;

		// Keep two key icons clear, wrapping below them in narrow windows.
		var width = Std.int(w()/Const.SCALE);
		var left = width<150 ? 4 : 36;
		objective.maxWidth = Math.max(1, width-left-14);
		objective.text = hint;
		panel.scaleX = objective.textWidth+10;
		panel.scaleY = objective.textHeight+4;
		panel.x = Math.max(left, Std.int((width-panel.scaleX)*0.5));
		panel.y = width<150 ? 16 : 4;
		objective.x = panel.x+5;
		objective.y = panel.y+2;
	}

	override function postUpdate() {
		super.postUpdate();

		if( invalidated ) {
			invalidated = false;
			render();
		}
	}
}
