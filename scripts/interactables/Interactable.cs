using Godot;

public abstract partial class Interactable : StaticBody3D
{
	[Export] public string PromptMessage { get; set; } = "Press E to interact";

	public virtual string GetPrompt(Player player)
	{
		return PromptMessage;
	}

	public abstract void Interact(Player player);
}
