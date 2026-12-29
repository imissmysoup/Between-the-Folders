using Godot;

public partial class RoomZone : Area3D
{
	[Export] public string RoomDisplayName { get; set; } = "Main Hall";

	[ExportGroup("Rain Acoustics (Update v2.0)")]
	[Export(PropertyHint.Range, "-60.0,0.0,0.5")]
	public float RainVolumeDb { get; set; } = -18.0f;

	[Export(PropertyHint.Range, "200.0,10000.0,50.0")]
	public float RainCutoffHz { get; set; } = 900.0f;

	[Export(PropertyHint.Range, "0.0,1.0,0.01")]
	public float RainReverbSize { get; set; } = 0.65f;

	[Export(PropertyHint.Range, "0.0,1.0,0.01")]
	public float RainReverbWet { get; set; } = 0.35f;

	private static Tween _rainTween;

	public override void _Ready()
	{
		BodyEntered += OnBodyEntered;
	}

	private void OnBodyEntered(Node3D body)
	{
		if (body is not Player) return;

		GameManager.Instance?.SetRoomInfo(RoomDisplayName, true);
		ApplyRainAcoustics();
	}

	private void ApplyRainAcoustics()
	{
		int busIdx = AudioServer.GetBusIndex("Rain");
		if (busIdx < 0) return;

		AudioEffectLowPassFilter lowPass = null;
		AudioEffectReverb reverb = null;

		for (int i = 0; i < AudioServer.GetBusEffectCount(busIdx); i++)
		{
			AudioEffect fx = AudioServer.GetBusEffect(busIdx, i);
			if (fx is AudioEffectLowPassFilter lp) lowPass = lp;
			else if (fx is AudioEffectReverb rv) reverb = rv;
		}

		float startVol = AudioServer.GetBusVolumeDb(busIdx);
		_rainTween?.Kill();
		_rainTween = GetTree().CreateTween().SetParallel(true);
		_rainTween.SetTrans(Tween.TransitionType.Sine).SetEase(Tween.EaseType.InOut);

		// Transisi halus volume hujan (1.2 detik)
		_rainTween.TweenMethod(
			Callable.From<float>(v => AudioServer.SetBusVolumeDb(busIdx, v)),
			startVol, RainVolumeDb, 1.2f
		);

		if (lowPass != null)
			_rainTween.TweenProperty(lowPass, "cutoff_hz", RainCutoffHz, 1.2f);

		if (reverb != null)
		{
			_rainTween.TweenProperty(reverb, "room_size", Mathf.Clamp(RainReverbSize, 0.0f, 1.0f), 1.2f);
			_rainTween.TweenProperty(reverb, "wet", Mathf.Clamp(RainReverbWet, 0.0f, 1.0f), 1.2f);
		}
	}
}
