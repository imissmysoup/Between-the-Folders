using Godot;
using System.Collections.Generic;

public partial class PhotoSequencePuzzle : Node3D
{
	[Export] public int[] CorrectOrder { get; set; } = { 2, 1, 3 };
	[Export] public Node3D RewardObject { get; set; } // Isi dengan node Kunci ke-3

	public bool IsSolved { get; private set; } = false;
	public bool IsResetting { get; private set; } = false;

	private readonly List<SequenceSwitch> _pressedSwitches = new();
	private uint _savedCollisionLayer = 1;

	public override void _Ready()
	{
		// Sembunyikan & matikan collision Kunci 3 sampai puzzle terpecahkan
		if (RewardObject != null)
		{
			RewardObject.Visible = false;
			if (RewardObject is CollisionObject3D col)
			{
				_savedCollisionLayer = col.CollisionLayer;
				col.CollisionLayer = 0;
			}
		}
	}

	public async void RegisterPress(SequenceSwitch sw)
	{
		if (IsSolved || IsResetting || _pressedSwitches.Contains(sw))
			return;

		_pressedSwitches.Add(sw);
		sw.SetSelectedVisual(true);

		// Tunggu sampai jumlah yang ditekan sama dengan panjang urutan kode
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
		}
		else
		{
			// Salah urutan: jeda sebentar lalu reset semua foto/tombol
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
		if (RewardObject == null) return;

		RewardObject.Visible = true;
		if (RewardObject is CollisionObject3D col)
			col.CollisionLayer = _savedCollisionLayer;
	}
}
