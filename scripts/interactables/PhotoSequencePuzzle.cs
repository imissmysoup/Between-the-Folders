using Godot;
using System.Collections.Generic;

public partial class PhotoSequencePuzzle : Node3D
{
	[Export] public int[] CorrectOrder { get; set; } = { 1, 2, 3, 4, 5 };
	[Export] public Node3D RewardObject { get; set; }
	[Export] public Node3D ObjectToHide { get; set; }

	[ExportGroup("Feedback Messages (Update v3.0)")]
	[Export] public string SolvedMessage { get; set; } = "Something metallic crashed down nearby.";
	[Export] public string[] WrongOrderMessages { get; set; } =
	{
		"I don't think that's right..",
		"That doesn't seem right"
	};

	[ExportGroup("Audio (Update v3.0)")]
	[Export] public AudioStream PaintingPressSfx { get; set; }
	[Export] public AudioStream WrongOrderSfx { get; set; }
	[Export] public AudioStream VentFallSfx { get; set; }
	[Export] public AudioStreamPlayer3D VentFallAudio3D { get; set; } // Opsional: 3D audio tepat di lokasi ventilasi jatuh

	public bool IsSolved { get; private set; } = false;
	public bool IsResetting { get; private set; } = false;

	private readonly List<SequenceSwitch> _pressedSwitches = new();
	private readonly Dictionary<CollisionObject3D, uint> _savedLayers = new();

	public override void _Ready()
	{
		if (RewardObject != null)
		{
			RewardObject.Visible = false;
			DisableCollisionsRecursive(RewardObject);
		}
	}

	private void DisableCollisionsRecursive(Node node)
	{
		if (node is CollisionObject3D col)
		{
			_savedLayers[col] = col.CollisionLayer;
			col.CollisionLayer = 0;
		}
		foreach (Node child in node.GetChildren())
			DisableCollisionsRecursive(child);
	}

	public async void RegisterPress(SequenceSwitch sw)
	{
		if (IsSolved || IsResetting || _pressedSwitches.Contains(sw))
			return;

		_pressedSwitches.Add(sw);
		sw.SetSelectedVisual(true);

		// Suara setiap kali lukisan dipencet
		if (PaintingPressSfx != null)
			GameManager.Instance?.PlayOneShotSfx(PaintingPressSfx, -4f, 0.94f, 1.06f);

		if (_pressedSwitches.Count < CorrectOrder.Length)
			return;

		bool isMatch = true;
		for (int i = 0; i < CorrectOrder.Length; i++)
		{
			if (_pressedSwitches[i].SwitchId != CorrectOrder[i])
			{
				isMatch = false;
				break;
			}
		}

		if (isMatch)
		{
			IsSolved = true;
			RevealReward();
			PlayVentFallSound();
			GameManager.Instance?.ShowFeedback(SolvedMessage);
		}
		else
		{
			IsResetting = true;
			await ToSignal(GetTree().CreateTimer(0.45f), SceneTreeTimer.SignalName.Timeout);

			if (WrongOrderSfx != null)
				GameManager.Instance?.PlayOneShotSfx(WrongOrderSfx, -5f, 0.95f, 1.02f);

			foreach (SequenceSwitch item in _pressedSwitches)
				item.SetSelectedVisual(false);

			_pressedSwitches.Clear();
			IsResetting = false;

			// Tampilkan teks secara random saat urutan salah
			if (WrongOrderMessages != null && WrongOrderMessages.Length > 0)
			{
				int idx = GD.RandRange(0, WrongOrderMessages.Length - 1);
				GameManager.Instance?.ShowFeedback(WrongOrderMessages[idx]);
			}
		}
	}

	private void PlayVentFallSound()
	{
		if (VentFallAudio3D != null && VentFallAudio3D.Stream != null)
		{
			VentFallAudio3D.Play();
		}
		else if (VentFallSfx != null)
		{
			GameManager.Instance?.PlayOneShotSfx(VentFallSfx, 0f, 0.97f, 1.03f);
		}
	}

	private void RevealReward()
	{
		if (ObjectToHide != null)
			ObjectToHide.Visible = false;

		if (RewardObject != null)
			RewardObject.Visible = true;

		foreach (var kv in _savedLayers)
		{
			if (IsInstanceValid(kv.Key))
				kv.Key.CollisionLayer = kv.Value;
		}
	}
}
