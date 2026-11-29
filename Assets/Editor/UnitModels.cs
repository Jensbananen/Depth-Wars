using UnityEngine;
using UnityEditor;
using System.Collections.Generic;

// Puts the fish models from Assets/Models/Units in the unit prefabs of the Sea Anemone, instead of the blocks.
// Happens by itself after the scripts load and after a model is imported again,
// and by hand with Depth Wars > Apply Unit Models.
[InitializeOnLoad]
public static class UnitModels
{
    private const string PrefabFolder = "Assets/Prefabs/Entities/Units/";
    private const string ModelFolder = "Assets/Models/Units/";
    private const string ModelName = "Model";

    // Prefab name and the name of its model
    private static readonly Dictionary<string, string> Models = new Dictionary<string, string>
    {
        { "Rookie", "Sardine" },
        { "Soldier", "Mackerel" },
        { "Guard", "Grouper" },
        { "Knight", "Barracuda" },
        { "Elite", "Parrotfish" },
        { "Champion", "MantaRay" },
    };

    static UnitModels()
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

    [MenuItem("Depth Wars/Apply Unit Models")]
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
        Debug.Log($"Unit models: {done} of {Models.Count} prefabs updated");
    }

    private static bool ApplyModel(string prefabPath, string modelPath)
    {
        GameObject model = AssetDatabase.LoadAssetAtPath<GameObject>(modelPath);
        Transform modelMesh = FindMesh(model);
        if (modelMesh == null)
        {
            Debug.LogWarning($"Unit models: no model at {modelPath}");
            return false;
        }

        GameObject root = PrefabUtility.LoadPrefabContents(prefabPath);
        try
        {
            // The old blocks (Body, Head and Shield) and the model of an earlier run
            while (root.transform.childCount > 0)
            {
                Object.DestroyImmediate(root.transform.GetChild(0).gameObject);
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

    // A model in Assets/Models/Units was imported again, for example after it was changed in Blender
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
