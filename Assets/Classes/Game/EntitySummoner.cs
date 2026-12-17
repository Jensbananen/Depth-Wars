using UnityEngine;
using System.Collections;
using System.Collections.Generic;

// Puts enemies in the game and takes them out again. Dead enemies aren't destroyed but turned off
// and kept in a pool per enemy type, the next spawn of that type reuses them (object pooling).
public class EntitySummoner : MonoBehaviour
{
    // Every enemy on the map right now, and their transforms for the MoveEnemiesJob
    public static List<Enemy> EnemiesInGame;
    public static List<Transform> EnemiesInGameTransform;
    // Prefab and pool of turned off enemies per EnemyID
    public static Dictionary<int, GameObject> EnemyPrefabs;
    public static Dictionary<int, Queue<Enemy>> EnemyObjectPools;

    // Called by the GameLoopManager every time the scene starts, also after a restart,
    // so the pools never hold enemies from the previous game
    public static void Init()
    {
        EnemyPrefabs = new Dictionary<int, GameObject>();
        EnemyObjectPools = new Dictionary<int, Queue<Enemy>>();
        EnemiesInGameTransform = new List<Transform>();
        EnemiesInGame = new List<Enemy>();

        EnemySummonData[] Enemies = Resources.LoadAll<EnemySummonData>("Enemies");

        foreach (EnemySummonData enemy in Enemies)
        {
            EnemyPrefabs.Add(enemy.EnemyID, enemy.EnemyPrefab);
            EnemyObjectPools.Add(enemy.EnemyID, new Queue<Enemy>());
        }
    }

    public static Enemy SummonEnemy(int EnemyID)
    {
        Enemy SummonedEnemy = null;

        if (EnemyPrefabs.ContainsKey(EnemyID)) 
        { 
            Queue<Enemy> ReferencedQueue = EnemyObjectPools[EnemyID];

            if (ReferencedQueue.Count > 0)
            {
             //Dequeue Enemy and initialize 

                SummonedEnemy = ReferencedQueue.Dequeue();
                SummonedEnemy.Init();

                SummonedEnemy.gameObject.SetActive(true);
            }
            else
            {
                //Instantiate new instance of enemy and initialize
                GameObject NewEnemy = Instantiate ( EnemyPrefabs[EnemyID], GameLoopManager.NodePositions[0], Quaternion.identity);
                SummonedEnemy = NewEnemy.GetComponent<Enemy>();
                SummonedEnemy.Init();
            }
        }
        else
        {
            Debug.Log($"ENTITYSUMMONER: ENEMY PREFAB NOT FOUND FOR ID {EnemyID}");
            return null;
        }
        EnemiesInGameTransform.Add(SummonedEnemy.transform);
        EnemiesInGame.Add(SummonedEnemy);
        SummonedEnemy.ID = EnemyID;
        return SummonedEnemy;
    }
    public static void RemoveEnemy(Enemy EnemyToRemove)
    {
        EnemyObjectPools[EnemyToRemove.ID].Enqueue(EnemyToRemove);
        EnemyToRemove.gameObject.SetActive(false);
        EnemiesInGameTransform.Remove(EnemyToRemove.transform);
        EnemiesInGame.Remove(EnemyToRemove);

    }
}
