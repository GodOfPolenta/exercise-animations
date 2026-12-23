# SPDX-License-Identifier: AGPL-3.0-or-later
"""Muscles and the two cameras of each exercise. cam: azimuth (0 = front, 180 = back), elevation, target, metres across."""
QUAD=['vastus-lateralis','vastus-medialis','rectus-femoris']; HAM=['biceps-femoris','semitendinosus']; DELT=['deltoid-ant','deltoid-lat','deltoid-post']
FORE=['forearm-flexors','brachioradialis']; ARMF=['biceps','brachialis']; CALF=['gastrocnemius','soleus']; GL='gluteus-maximus'; ES='erector-spinae'
def M(p,s=()):
    f=lambda L:[y for x in L for y in (x if isinstance(x,list) else [x])]
    return {**dict.fromkeys(f(s),.5),**dict.fromkeys(f(p),1)}
V={
'ohp':(M(['deltoid-ant','deltoid-lat'],['triceps','trapezius','serratus']),(-34, 6, (-0.02, -0.015, 1.133), 2.457),(-146, 6, (-0.089, 0.062, 1.133), 2.458)),
'rdl':(M([HAM,GL],[ES,'adductors',FORE]),(-52, 8, (0.01, -0.039, 0.864), 1.914),(-124, 10, (-0.085, 0.06, 0.882), 1.877)),
'curl21':(M(['biceps'],['brachialis',FORE]),(-34, 6, (0.046, 0.091, 0.872), 1.899),(-146, 8, (-0.138, 0.13, 0.873), 1.902)),
'hammer':(M(['brachioradialis','brachialis'],['biceps','forearm-flexors']),(-36, 6, (0.071, 0.09, 0.875), 1.901),(-140, 8, (-0.084, 0.089, 0.875), 1.901)),
'latraise':(M(['deltoid-lat'],['deltoid-ant','deltoid-post','trapezius']),(-22, 10, (0.002, 0.011, 0.874), 1.896),(-158, 10, (-0.071, 0.019, 0.88), 1.885)),
'lunge':(M([QUAD,GL],[HAM,'adductors','soleus']),(50, 6, (0.014, -0.209, 0.857), 1.94),(125, 8, (0.006, -0.203, 0.851), 1.95)),
'calf':(M(CALF,['peroneus']),(50, 8, (-0.011, 0.061, 0.94), 2.198),(140, 8, (0.028, 0.061, 0.963), 2.149)),
'pulldown':(M(['latissimus'],['teres-major',ARMF,'deltoid-post','trapezius']),(35, 8, (-0.044, 0.237, 1.008), 2.533),(140, 8, (0.018, 0.181, 1.001), 2.485)),
'cablerow':(M(['latissimus','trapezius'],['teres-major',ARMF,'deltoid-post',ES]),(56, 10, (-0.056, 0.554, 1.001), 2.505),(125, 14, (0.014, 0.518, 1.065), 2.392)),
'ohtri':(M(['triceps']),(60, 6, (0.049, -0.321, 1.047), 2.325),(120, 8, (-0.068, -0.373, 1.009), 2.516)),
'cablelat':(M(['deltoid-lat'],['deltoid-ant','deltoid-post','trapezius']),(12, 6, (-0.187, -0.001, 1.059), 2.364),(168, 6, (-0.124, 0.015, 1.065), 2.297)),
'cablecrunch':(M(['rectus-abdominis'],['obliques']),(62, 10, (-0.009, 0.187, 1.0), 2.492),(128, 8, (-0.031, 0.129, 0.974), 2.525)),
'revfly':(M(['deltoid-post'],['trapezius','infraspinatus','teres-major']),(38, 14, (-0.065, 0.066, 0.577), 1.709),(150, 22, (0.181, 0.007, 0.578), 1.714)),
'pullup':(M(['latissimus'],['teres-major',ARMF,'trapezius',FORE]),(-14, -9, (0.111, 0.31, 1.248), 2.777),(166, 3, (0.015, 0.254, 1.246), 2.862)),
'legraise':(M(['rectus-abdominis'],['obliques','rectus-femoris','tensor-fasciae',FORE]),(50, 3, (0.02, -0.082, 1.11), 2.626),(125, 3, (-0.076, -0.174, 1.086), 2.896)),
'lmrow':(M(['latissimus','trapezius'],['teres-major',ARMF,'deltoid-post',ES]),(52, 8, (0.069, -0.493, 0.65), 2.114),(125, 14, (-0.176, -0.732, 0.579), 2.294)),
'dip':(M(['triceps'],['pectoralis','deltoid-ant']),(-42, 5, (-0.027, -0.107, 1.1), 2.553),(-118, 8, (0.033, -0.142, 1.081), 2.567)),
'legcurl':(M([HAM],['gastrocnemius']),(55, 18, (-0.012, -0.01, 0.512), 1.748),(125, 24, (-0.057, -0.093, 0.512), 1.764)),
'jshoulder':(M(['deltoid-ant','deltoid-lat'],['triceps','trapezius','serratus']),(74,5,(0,.32,1.06),2.45),(142,6,(0,.20,1.06),2.45)),
'jrow':(M(['latissimus','trapezius'],['deltoid-post','teres-major','infraspinatus',ARMF,ES]),(86,6,(0,.15,.95),2.4),(128,14,(0,.15,.95),2.5)),
'jleg':(M([QUAD,GL],['adductors',HAM]),(74,8,(0,.22,.86),2.3),(118,12,(0,.22,.86),2.3)),
'jchest':(M(['pectoralis'],['deltoid-ant','triceps']),(-34, 16, (-0.05, 0.1, 0.95), 2.5),(-104, 10, (0, 0.1, 0.95), 2.45)),
'legext':(M([QUAD]),(48, 12, (-0.069, 0.196, 0.705), 1.611),(118, 10, (0.041, 0.182, 0.662), 1.657)),
'backext':(M([ES,GL],[HAM]),(62, 8, (0.013, 0.128, 0.757), 1.787),(125, 18, (-0.005, 0.035, 0.722), 1.954)),
'hipthrust':(M([GL],[HAM,QUAD,'adductors']),(38, 17, (-0.024, 0.237, 0.351), 1.812),(68, 4, (-0.021, 0.246, 0.425), 1.643)),
'sideplank':(M(['obliques'],['rectus-abdominis','gluteus-medius','deltoid-lat']),(8, 13, (-0.586, 0.072, 0.387), 2.221),(172, 15, (-0.566, 0.028, 0.388), 2.157)),
'birddog':(M([ES,GL],[HAM,'deltoid-ant','trapezius']),(62, 10, (-0.041, 0.075, 0.287), 2.155),(140, 20, (0.031, -0.082, 0.297), 1.791)),
'landmine':(M(['obliques'],['rectus-abdominis',DELT,'serratus']),(-36, 8, (0.162, 0.643, 0.687), 2.179),(-150, 10, (-0.015, 0.449, 0.755), 2.052)),
'walk':(M([GL,CALF],[HAM,QUAD]),(60, 7, (-0.013, 0.238, 0.835), 2.206),(118, 9, (0.028, 0.139, 0.841), 2.206)),
'squat':(M([QUAD,GL],['adductors',HAM,ES,'soleus']),(-40, 8, (-0.073, -0.044, 0.855), 1.908),(-140, 8, (-0.072, 0.045, 0.866), 1.885)),
'bench':(M(['pectoralis'],['triceps','deltoid-ant']),(35, 46, (0.133, -0.294, 0.596), 2.241),(145, 30, (-0.029, -0.262, 0.611), 1.931)),
}
