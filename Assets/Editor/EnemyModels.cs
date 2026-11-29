using UnityEngine;
using UnityEditor;
using System.Collections.Generic;

// Puts the plastic waste models from Assets/Models/Enemies in the enemy prefabs.
// The block ("Cube") stays as an invisible collider, so hovering with the mouse still works, and the model goes next to it.
// Happens by itself after the scripts load and after a model is imported again,
// and by hand with Depth Wars > Apply Enemy Models.
[InitializeOnLoad]
public static class EnemyModels
{
    private const string PrefabFolder = "Assets/Prefabs/Entities/Enemies/";
    private const string ModelFolder = "Assets/Models/Enemies/";
    private const string ModelName = "Model";

    // Prefab name and the name of its model
    private static readonly Dictionary<string, string> Models = new Dictionary<string, string>
    {
        { "Normal", "PlasticBottle" },
        { "Speedy", "Straw" },
        { "Heavy", "Bucket" },
        { "Mini Boss", "SixPackRings" },
        { "Summoner", "PlasticBag" },
        { "Super Heavy", "FishCrate" },
        { "Heavy Boss", "Jerrycan" },
        { "Speedy Boss", "FlipFlop" },
        { "Summoner Boss", "GhostNet" },
        { "Elite Mini Boss", "GardenChair" },
        { "Final Boss", "PlasticSoup" },
    };

    static EnemyModels()
    {
        // Not during the loading itself, the asset database may not be ready yet
        EditorApplication.delayCall += ApplyMissing;
    }

    // Only the prefabs that don't have their model yet
    private static void ApplyMissing()
    {
        foreach (KeyValuePair<string, string> pair in Models)
        {
            string prefabPath = PrefabFolder + pair.Key + ".prefab";
            GameObject prefab = AssetDatabase.LoadAssetAtPath<GameObject>(prefabPath);
            if (prefab != null && prefab.transform.Find(ModelName) == null)
            {
                ApplyModel(prefabPath, ModelFolder + pair.Value + ".fbx");
            }
        }
    }

    [MenuItem("Depth Wars/Apply Enemy Models")]
    public static void Apply()
    {
        int done = 0;
        foreach (KeyValuePair<string, string> pair in Models)
        {
            if (ApplyModel(PrefabFolder + pair.Key + ".prefab", ModelFolder + pair.Value + ".fbx"))
            {
                done++;
            }
        }
        Debug.Log($"Enemy models: {done} of {Models.Count} prefabs updated");
    }

    private static bool ApplyModel(string prefabPath, string modelPath)
    {
        GameObject model = AssetDatabase.LoadAssetAtPath<GameObject>(modelPath);
        Transform modelMesh = FindMesh(model);
        if (modelMesh == null)
        {
            Debug.LogWarning($"Enemy models: no model at {modelPath}");
            return false;
        }

        GameObject root = PrefabUtility.LoadPrefabContents(prefabPath);
        try
        {
            // The block only keeps its collider
            Transform block = root.transform.Find("Cube");
            if (block != null)
            {
                Object.DestroyImmediate(block.GetComponent<MeshRenderer>());
                Object.DestroyImmediate(block.GetComponent<MeshFilter>());
            }

            Transform old = root.transform.Find(ModelName);
            if (old != null)
            {
                Object.DestroyImmediate(old.gameObject);
            }

            // The copy keeps the rotation the FBX import gave it, its origin is on the ground in the middle
            GameObject copy = Object.Instantiate(modelMesh.gameObject, root.transform, false);
            copy.name = ModelName;
            copy.transform.localPosition = Vector3.zero;

            PrefabUtility.SaveAsPrefabAsset(root, prefabPath);
            return true;
        }
        finally
        {
            PrefabUtility.UnloadPrefabContents(root);
        }
    }

    // An FBX with only one object becomes that object itself in Unity, with more objects it is a child
    private static Transform FindMesh(GameObject model)
    {
        if (model == null)
        {
            return null;
        }
        if (model.GetComponent<MeshFilter>() != null)
        {
            return model.transform;
        }
        return model.transform.Find(ModelName);
    }

    // A model in Assets/Models/Enemies was imported again, for example after it was changed in Blender
    private class ModelImportWatcher : AssetPostprocessor
    {
        private static void OnPostprocessAllAssets(string[] imported, string[] deleted, string[] moved, string[] movedFrom)
        {
            foreach (string path in imported)
            {
                if (path.StartsWith(ModelFolder) && path.EndsWith(".fbx"))
                {
                    EditorApplication.delayCall += Apply;
                    return;
                }
            }
        }
    }
}
