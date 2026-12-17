using UnityEngine;
using System.Collections;
using System.Collections.Generic;

// Links an enemy prefab to a number. Waves and summoning enemies only use the number,
// the EntitySummoner loads every EnemySummonData in Resources/Enemies to find the prefab.
[CreateAssetMenu(fileName = "New EnemySummonData", menuName = "Create EnemySummonData")]
public class EnemySummonData : ScriptableObject
{
    // The enemy that is spawned for this ID
    public GameObject EnemyPrefab;
    // Number used in WaveGroup.EnemyID and Enemy.SummonIDs, must be different for every enemy
    public int EnemyID;
}
