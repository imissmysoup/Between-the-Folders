using Godot;
using System.Collections.Generic;

public partial class PhotoSequencePuzzle : Node3D
{
	[Export] public int[] CorrectOrder { get; set; } = { 4, 5, 1, 3, 2 };
	[Export] public Node3D RewardObject { get; set; }
	[Export] public Node3D ObjectToHide { get; set; }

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
			GameManager.Instance?.ShowFeedback("A hidden latch clicked open nearby.");
		}
		else
		{
			IsResetting = true;
			await ToSignal(GetTree().CreateTimer(0.45f), SceneTreeTimer.SignalName.Timeout);

			foreach (SequenceSwitch item in _pressedSwitches)
				item.SetSelectedVisual(false);

			_pressedSwitches.Clear();
			IsResetting = false;
		}
	}

	private void RevealReward()
	{
		if (ObjectToHide != null)
		ObjectToHide.Visible = false;
		RewardObject.Visible = true;
		foreach (var kv in _savedLayers)
		{
			if (IsInstanceValid(kv.Key))
				kv.Key.CollisionLayer = kv.Value;
		}
	}
}
