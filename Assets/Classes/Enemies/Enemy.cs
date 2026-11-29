using UnityEngine;
using System.Collections;
using System.Collections.Generic;
public class Enemy : MonoBehaviour
{
    // Name shown when the mouse is on the enemy, the name of the GameObject when empty
    public string EnemyName;
    public int NodeIndex;
    public float MaxHealth;
    public float Health;
    public float Speed;
    public int ID;
    // Lives the player loses when this enemy reaches the end of the path
    public int LivesDamage = 1;
    // Money the player gets for killing this enemy
    public int MoneyReward = 10;
    // Damage types this enemy takes less damage from
    public DamageResistance[] Resistances;

    // Part of the speed taken away by slow towers, 0.5 = half as fast
    [HideInInspector] public float SlowAmount;
    [HideInInspector] public float SlowTimeLeft;
    // Damage per second from a poison tower, and how long it still lasts
    [HideInInspector] public float PoisonDamage;
    [HideInInspector] public float PoisonTimeLeft;
    public float CurrentSpeed => Speed * (1f - SlowAmount);

    [Header("Summoning")]
    // Every SummonInterval seconds SummonCount enemies appear at this enemy's spot on the path,
    // each one picked at random from SummonIDs. 0 means it never summons.
    public int[] SummonIDs;
    public int SummonCount = 1;
    public float SummonInterval = 0f;

    [Header("Stun")]
    // Every StunInterval seconds the towers within StunRadius stop for StunDuration seconds
    public float StunInterval = 0f;
    public float StunRadius = 6f;
    public float StunDuration = 1.5f;

    private float SummonTimer;
    private float PoisonTickTimer;
    private float PoisonToDeal;
    private Renderer[] Renderers;
    private MaterialPropertyBlock TintBlock;
    // Poison is dealt in small steps, so the damage numbers don't show up every frame
    private const float PoisonTickInterval = 0.5f;
    private static readonly Color PoisonTint = new Color(0.55f, 0.9f, 0.15f);
    private float StunTimer;
    private CircleIndicator StunPulse;
    private float StunPulseTimeLeft;
    private const float StunPulseDuration = 0.3f;

    // Middle of the model, towers aim here so big enemies aren't hit at their feet
    public Vector3 AimPoint => transform.position + AimOffset;
    private Vector3 AimOffset;
    // Half the width of the model
    public float Radius { get; private set; }

    void Awake()
    {
        Renderer model = GetComponentInChildren<Renderer>();
        AimOffset = model != null ? model.bounds.center - transform.position : Vector3.up * 0.5f;
        Radius = model != null ? model.bounds.extents.x : 0.5f;
        Renderers = GetComponentsInChildren<Renderer>();
        gameObject.AddComponent<EnemyHealthBar>();
    }

    public void Init()
    {
        Health = MaxHealth;
        transform.position = GameLoopManager.NodePositions[0];
        NodeIndex = 0;
        // Facing the first part of the path, enemies from the pool still look the way they walked last time
        Vector3 firstStep = GameLoopManager.NodePositions.Length > 1 ? GameLoopManager.NodePositions[1] - GameLoopManager.NodePositions[0] : Vector3.forward;
        firstStep.y = 0f;
        if (firstStep.sqrMagnitude > 0.0001f)
        {
            transform.rotation = Quaternion.LookRotation(firstStep);
        }
        SlowAmount = 0f;
        SlowTimeLeft = 0f;
        // Enemies come back from the pool, nothing of the last life may stay
        EndPoison();
        SummonTimer = SummonInterval;
        StunTimer = StunInterval;
    }

    // Part of the damage of this type that is left, 1 without a resistance
    public float GetDamageMultiplier(DamageType type)
    {
        if (Resistances != null)
        {
            foreach (DamageResistance resistance in Resistances)
            {
                if (resistance.Type == type)
                {
                    return 1f - resistance.Amount;
                }
            }
        }
        return 1f;
    }

    // Stronger poison replaces weaker poison, the same poison only lasts longer. Weaker poison does nothing.
    public void ApplyPoison(float damagePerSecond, float duration)
    {
        if (damagePerSecond > PoisonDamage)
        {
            if (PoisonTimeLeft <= 0f)
            {
                PoisonTickTimer = PoisonTickInterval;
                SetTint(true);
            }
            PoisonDamage = damagePerSecond;
            PoisonTimeLeft = duration;
        }
        else if (damagePerSecond == PoisonDamage)
        {
            PoisonTimeLeft = Mathf.Max(PoisonTimeLeft, duration);
        }
    }

    // A poison tower prefers enemies that don't have its poison yet, or only for a short while longer
    public bool HasPoison(float damagePerSecond)
    {
        return PoisonTimeLeft > 1f && PoisonDamage >= damagePerSecond;
    }

    private void TickPoison(float deltaTime)
    {
        if (PoisonTimeLeft <= 0f)
        {
            return;
        }

        float time = Mathf.Min(deltaTime, PoisonTimeLeft);
        PoisonToDeal += PoisonDamage * time;
        PoisonTimeLeft -= time;
        PoisonTickTimer -= time;

        if (PoisonTickTimer <= 0f || PoisonTimeLeft <= 0f)
        {
            PoisonTickTimer = PoisonTickInterval;
            float damage = PoisonToDeal;
            PoisonToDeal = 0f;
            GameLoopManager.DamageEnemy(this, damage, DamageType.Poison);
        }

        if (PoisonTimeLeft <= 0f)
        {
            EndPoison();
        }
    }

    private void EndPoison()
    {
        PoisonDamage = 0f;
        PoisonTimeLeft = 0f;
        PoisonToDeal = 0f;
        SetTint(false);
    }

    // Green while poisoned. A property block, so the shared material of all enemies stays the same.
    private void SetTint(bool poisoned)
    {
        if (TintBlock == null)
        {
            TintBlock = new MaterialPropertyBlock();
        }

        foreach (Renderer part in Renderers)
        {
            if (!poisoned)
            {
                part.SetPropertyBlock(null);
                continue;
            }

            Color color = Color.Lerp(part.sharedMaterial.color, PoisonTint, 0.6f);
            part.GetPropertyBlock(TintBlock);
            TintBlock.SetColor("_BaseColor", color);
            TintBlock.SetColor("_Color", color);
            part.SetPropertyBlock(TintBlock);
        }
    }

    // A stronger slow replaces a weaker one, the same slow only refreshes the timer
    public void ApplySlow(float amount, float duration)
    {
        if (amount > SlowAmount)
        {
            SlowAmount = amount;
            SlowTimeLeft = duration;
        }
        else if (amount == SlowAmount)
        {
            SlowTimeLeft = Mathf.Max(SlowTimeLeft, duration);
        }
    }

    // Called by the game loop every frame
    public void TickEffects(float deltaTime)
    {
        if (SlowTimeLeft > 0f)
        {
            SlowTimeLeft -= deltaTime;
            if (SlowTimeLeft <= 0f)
            {
                SlowAmount = 0f;
            }
        }

        TickPoison(deltaTime);
        UpdateStunPulse(deltaTime);

        // Abilities stop once the enemy reached the end of the path
        if (NodeIndex >= GameLoopManager.NodePositions.Length)
        {
            return;
        }

        if (SummonInterval > 0f && SummonIDs != null && SummonIDs.Length > 0)
        {
            SummonTimer -= deltaTime;
            if (SummonTimer <= 0f)
            {
                SummonTimer = SummonInterval;
                SoundManager.Play(Sound.Summon);
                for (int i = 0; i < SummonCount; i++)
                {
                    int id = SummonIDs[Random.Range(0, SummonIDs.Length)];
                    GameLoopManager.EnqueueSummonAt(id, transform.position, NodeIndex);
                }
            }
        }

        if (StunInterval > 0f)
        {
            StunTimer -= deltaTime;
            if (StunTimer <= 0f)
            {
                StunTimer = StunInterval;
                StunTowers();
                SoundManager.Play(Sound.Stun);
            }
        }
    }

    private void StunTowers()
    {
        float radiusSqr = StunRadius * StunRadius;
        foreach (TowerBehaviour tower in GameLoopManager.TowersInGame)
        {
            Vector3 offset = tower.transform.position - transform.position;
            offset.y = 0f;
            if (offset.sqrMagnitude <= radiusSqr)
            {
                tower.Stun(StunDuration);
            }
        }

        // Short purple ring so the player sees where the stun reached
        if (StunPulse == null)
        {
            StunPulse = CircleIndicator.Create("Stun Pulse", 0.12f);
            StunPulse.transform.SetParent(transform, false);
            StunPulse.SetColor(new Color(0.75f, 0.3f, 1f));
            StunPulse.SetRadius(StunRadius);
        }
        StunPulse.SetVisible(true);
        StunPulseTimeLeft = StunPulseDuration;
    }

    private void UpdateStunPulse(float deltaTime)
    {
        if (StunPulse == null || StunPulseTimeLeft <= 0f)
        {
            return;
        }

        StunPulseTimeLeft -= deltaTime;
        if (StunPulseTimeLeft <= 0f)
        {
            StunPulse.SetVisible(false);
        }
    }

}
