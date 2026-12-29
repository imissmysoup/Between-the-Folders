using Godot;

[Tool]
public partial class DoorPlaque : Node3D
{
	private string _plaqueText = "Storage Room";
	private int _fontSize = 96;
	private float _pixelSize = 0.0003f;
	private int _outlineSize = 8;
	private Color _textColor = Colors.White;

	[Export]
	public string PlaqueText
	{
		get => _plaqueText;
		set { _plaqueText = value; UpdatePlaque(); }
	}

	[Export]
	public int FontSize
	{
		get => _fontSize;
		set { _fontSize = value; UpdatePlaque(); }
	}

	[Export]
	public float PixelSize
	{
		get => _pixelSize;
		set { _pixelSize = value; UpdatePlaque(); }
	}

	[Export]
	public int OutlineSize
	{
		get => _outlineSize;
		set { _outlineSize = value; UpdatePlaque(); }
	}

	[Export]
	public Color TextColor
	{
		get => _textColor;
		set { _textColor = value; UpdatePlaque(); }
	}

	[Export] public Label3D LabelNode { get; set; }

	public override void _Ready()
	{
		UpdatePlaque();
	}

	private void UpdatePlaque()
	{
		if (!IsInsideTree()) return;

		Label3D lbl = LabelNode ?? GetNodeOrNull<Label3D>("PlakatPintu/RoomTitle");
		if (lbl == null) return;

		lbl.Text = _plaqueText;
		lbl.FontSize = _fontSize;
		lbl.PixelSize = _pixelSize;
		lbl.OutlineSize = _outlineSize;
		lbl.Modulate = _textColor;
	}
}
