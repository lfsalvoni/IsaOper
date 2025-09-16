#!/usr/bin/perl 
##############################################################################
# Nombre Clase: 	Sucursal
# Ubicación:		Ope
# Descripción: 		Administra Sucursal
#
# Version:				1.00
# Fecha de Release:		06/11/2014
# Autor:				Martha Quinteros
# Version:				2.00
# Fecha de Release:		06/11/2014
# Autor:				Martha Quinteros 
# Comentarios : 		Actualización regional
##############################################################################
package Ope::Sucursal;

use strict;

sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $id_sucursal		= shift;
	

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( $id_sucursal ne "" ) {
		$object->getDatosSucursal($id_sucursal);
	}
	else {
		$object->inicializoSucursal( );
	}

	return $object;
}


sub getDatosSucursal {
	my $object       	= shift;
	my $id_sucursal		= shift;
	

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT isuc.*, p.nombre as nombre_pais ";
	$queryst.=" FROM isa_sucursales isuc, isa_paises p";
	$queryst.=" WHERE isuc.id_sucursal =" .  $id_sucursal;
	$queryst.="  AND isuc.id_pais = p.id_pais ";

	##$Std::Config::debugging_digikol->ShowOnDebug('SUCURSAL QUERY: ' . $queryst . " --- "  . '<br>');
	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('id_sucursal',	   		$query_rec->{'id_sucursal'} );
	$object->setProperty('nombre_sucursal',		$query_rec->{'nombre_sucursal'} );
	$object->setProperty('nombre_db', 	  		$query_rec->{'nombre_db'} );
	$object->setProperty('schema_db', 	  		$query_rec->{'schema_db'} );
	$object->setProperty('clave_db', 	  		$query_rec->{'clave_db'} );
	$object->setProperty('habilita',		 	$query_rec->{'habilita'} );
	$object->setProperty('dblink',		 		$query_rec->{'nombre_db'} . "." . $query_rec->{'schema_db'} . "." );
	$object->setProperty('calle',		 		$query_rec->{'calle'} );
	$object->setProperty('estado_dir',		 	$query_rec->{'estado_dir'} );
	$object->setProperty('id_pais',		 		$query_rec->{'id_pais'} );
	$object->setProperty('logo',		 		$query_rec->{'logo'} );
	$object->setProperty('nro_proforma',		$query_rec->{'nro_proforma'} );
	$object->setProperty('email',				$query_rec->{'email'} );
	$object->setProperty('phone',				$query_rec->{'phone'} );
	$object->setProperty('nombre_empresa',		$query_rec->{'nombre_empresa'} );
	$object->setProperty('fax',					$query_rec->{'fax'} );
	$object->setProperty('web_site',			$query_rec->{'web_site'} );
	$object->setProperty('nombre_pais',			$query_rec->{'nombre_pais'} );
	$object->setProperty('id_company', 			$query_rec->{'id_company'});
	
		
	return 1;
}
sub updateNro_proforma {
	my $object	= shift;
	my $nro_proforma = shift;
	
	my $query	= Std::Query->new($object->{'CONEXION'});		
	my $result	= "";
	$query->inittran(); 
	
	my $txtconsulta = "";
	$txtconsulta .= " UPDATE isa_sucursales  ";
	$txtconsulta .= "   SET nro_proforma 	= " . $nro_proforma;
	$txtconsulta .= " WHERE 1=1 ";
	$txtconsulta .= " AND id_sucursal = " 	. $object->getProperty('id_sucursal') 		. " ";	
	   
	$Std::Config::debugging_digikol->ShowOnDebug('Sucursal:update nro_proforma: ' . $txtconsulta . " --- "  . '<br>');
	$result = $query->ejecutatran($txtconsulta);
	
	if ($result)
	{
		return $result;
	}
		
	$query->committran();
	return 0;
	
}
sub getTablaOCFacturas {
	my $object       	= shift;
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	
	my $queryst="";
	$queryst.=" SELECT tabla_relacion";
	$queryst.=" FROM isa_sucursales_tablas ";
	$queryst.=" WHERE id_sucursal =" .  $object->{'id_sucursal'};
	$queryst.=" AND tipo_relacion = 'OC_FAC'" ;
	 $Std::Config::debugging_digikol->ShowOnDebug('SUCURSAL PM Consulta tabla OC_FAC: ' . $queryst .  "<br>");
	my $query_rec = $query->queryrecord($queryst);
	
	$object->setProperty('tabla_relacion_OC_FAC',	   		$query_rec->{'tabla_relacion'} );
		
	return 1;
}	

sub getInfoBanco {
	my $object       	= shift;
	my $id_banco		= shift;
	

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $queryst="";
	$queryst.=" SELECT *";
	$queryst.=" FROM isa_sucursales_bancos ";
	$queryst.=" WHERE id_sucursal 	=" .  $object->getProperty('id_sucursal');
	$queryst.=" AND  id_banco 		=" .  $id_banco;
    $Std::Config::debugging_digikol->ShowOnDebug('Sucursal banco --> 	: ' . $queryst .  "<br>");
	
	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('id_banco',	   	$query_rec->{'id_banco'} );
	$object->setProperty('banco',			$query_rec->{'banco'} );
	$object->setProperty('moneda', 	  		$query_rec->{'moneda'} );
	$object->setProperty('ABA', 	  		$query_rec->{'ABA'} );
	$object->setProperty('swift', 	  		$query_rec->{'swift'} );
	$object->setProperty('beneficiario',	$query_rec->{'beneficiario'} );
	$object->setProperty('nro_cuenta',		$query_rec->{'nro_cuenta'} );
	$object->setProperty('bk_direccion',	$query_rec->{'bk_direccion'} );
	$object->setProperty('bk_piso',			$query_rec->{'bk_piso'} );
	$object->setProperty('bk_estado',		$query_rec->{'bk_estado'} );
	$object->setProperty('bk_cp',			$query_rec->{'bk_cp'} );																 
	

}

sub getSucursalCRM {
	my $object       	= shift;
	
	

	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $queryst="";
	$queryst.=" SELECT id_empresa_CRM";
	$queryst.=" FROM isa_sucursales_CRM ";
	$queryst.=" WHERE id_sucursal 	=" .  $object->getProperty('id_sucursal');
	
    $Std::Config::debugging_digikol->ShowOnDebug('Sucursal.pm --> Sucursal CRM --> 	: ' . $queryst .  "<br>");
	
	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('id_empresa_CRM',	   	$query_rec->{'id_empresa_CRM'} );
															 
	

}
sub inicializoSucursal{
	my $object 		= shift;
	

	$object->setProperty('id_sucursal',	   		'');
	$object->setProperty('nombre_sucursal',		'');
	$object->setProperty('nombre_db', 	  		'');
	$object->setProperty('schema_db', 	  		'');
	$object->setProperty('clave_db', 			'');
	$object->setProperty('habilita', 	  		'');
	$object->setProperty('dblink',		 		'');
	$object->setProperty('calle',		 		'');
	$object->setProperty('estado_dir',		 	'');
	$object->setProperty('id_pais',		 		'');
	$object->setProperty('logo',		 		'');
	$object->setProperty('nro_proforma',		'' );
	$object->setProperty('email',				'' );
	$object->setProperty('phone',				'' );
	$object->setProperty('nombre_empresa',		'' );
	$object->setProperty('fax',					'' );
	$object->setProperty('web_site',			'' );
	$object->setProperty('nombre_pais',			'' );
	

	return 1;
}

sub getProperty {
	my $object = shift;
	my $campo  = shift;

	return $object->{$campo};
}

sub setProperty {
	my $object = shift;
	my $campo  = shift;
	my $valor  = shift;
	$object->{$campo} = $valor;
	return $object->{$campo};
}

sub armoComboSucursalesClientes {
	my $object				= shift;
	my $sucursal_selected	= shift;
	my $cliente_selected	= shift;
	my $campo_sucursal		= shift;
	my $campo_cliente		= shift;
	my $form				= shift;
	my $id_usuario			= shift; 
	my $condicion			= shift;
	my $buscador			= shift;
	my $estado_cli			= shift;
	my $mostrar_regla		= shift;
	my $atributos_cliente	= shift;
	
	
	
	#===== Sucursales

    my $query = Std::Query->new( $object->{'CONEXION'});

    my $query_stmt  = "";
    $query_stmt   = "SELECT isuc.* "; 
    $query_stmt   .= " FROM  isa_sucursales isuc, seg_sucursalesusuarios usuc  "; 
	$query_stmt   .= " WHERE isuc.id_sucursal = usuc.id_sucursal ";
	$query_stmt   .= "   AND usuc.id_usuario = '" . $id_usuario . "' ";
	$query_stmt   .= "   " . $condicion;
	$query_stmt   .= " ORDER BY id_sucursal asc ";

	$Std::Config::debugging_digikol->ShowOnDebug('SUCURSAL PM armoComboSucursalesClientes: ' . $query_stmt .  "<br>");
    $query->querymultiple($query_stmt);
        
    my $filas_sucursales	=$query->getfilas();
    my $cantfilas_sucursales=$query->getcantfilas();

	if ($sucursal_selected eq "")
		{$sucursal_selected = $filas_sucursales->[0]{'id_sucursal'};}
		
	my $txt_combosucursal="";
	my $txt_java="";
	my $txt_combocliente="";
	
	if ($buscador)
	{
		$txt_combocliente.="<div class=\"ui-widget\" >";
	}	

	##===== Inicializo Combos
	$txt_combosucursal.="<SELECT id=\"" . $campo_sucursal . "\" name=\"" . $campo_sucursal . "\" onChange=\"redirectCliente(this.options.selectedIndex)\">\n";
	$txt_combocliente.="<SELECT id=\"" . $campo_cliente . "\" name=\"" . $campo_cliente . "\"   ".$atributos_cliente.">\n";

	##===== Inicializo Script

	$txt_java.="<SCRIPT>\n";
	$txt_java.="	<!--\n";
	$txt_java.="	var groupsCliente=document." .  $form . "." . $campo_sucursal . ".options.length\n";
	$txt_java.="	var groupCliente=new Array(groupsCliente)\n";
	$txt_java.="	for (i=0; i<groupsCliente; i++)\n";
	$txt_java.="	groupCliente[i]=new Array()\n";
	
	
    for (my $indice_sucursal=0; $indice_sucursal<$cantfilas_sucursales; $indice_sucursal++) 
	{
   			##Si vino mostrar_regla muestro en los parentesis la regla comercial, sino sigo mostrando el cod_cliente
			my $descrip_cliente = '';
			if ($mostrar_regla)
			{
				$descrip_cliente = "REPLACE(concat(RAZON_SOCI COLLATE Modern_Spanish_CI_AI , ' (' COLLATE
									Modern_Spanish_CI_AI, (select top 1 nombre_regla from  isa_ac_reglas_cab r 
									join isa_ac_clientes c on c.id_cliente = ID_GVA14 
									and c.id_regla = r.id_regla 
									and c.id_sucursal = ".$filas_sucursales->[$indice_sucursal]{'id_sucursal'}."
									where r.fecha_cierre is null
									)COLLATE Modern_Spanish_CI_AI
									, ')' COLLATE Modern_Spanish_CI_AI)COLLATE Modern_Spanish_CI_AI, CHAR(13)+CHAR(10), '')";
			}else{
				$descrip_cliente = "REPLACE((RAZON_SOCI + ' (' + COD_CLIENT COLLATE Modern_Spanish_CI_AI + 		
									')'), CHAR(13)+CHAR(10), '')";
			}	
			
   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
   				{
   					$txt_combosucursal.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\" selected>" . 
											$filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";
		
					if (!$cliente_selected)
		   			 	{$txt_combocliente.="<option value=\"0\"> </option>\n";}
		  			else
		       			{
							### Voy a buscar el registro de este cliente en la tabla que corresponde.
							my $tabla = $filas_sucursales->[$indice_sucursal]{'nombre_db'} . "." 
									. $filas_sucursales->[$indice_sucursal]{'schema_db'} . ".";
							my $query_stmt  = "";
							$query_stmt   = "SELECT ID_GVA14 as id_cliente,  ".$descrip_cliente."  as desc_cliente "; 
							$query_stmt   .= " FROM  " . $tabla . $Tango::Config::tablaclientes . " "; 
							$query_stmt   .= " WHERE 1=1 " ;
							$query_stmt   .= "  AND ID_GVA14 = " . $cliente_selected ;
							$query_stmt   .= " ORDER BY RAZON_SOCI ";
							my $query_rec = $query->queryrecord($query_stmt);
							$txt_combocliente.="<option value=\"" . $query_rec->{'id_cliente'} . "\">" . 
														 $query_rec->{'desc_cliente'} . "</option>\n";
			
							####$txt_combocliente.="<option value=\"0\">Cliente Desconocido</option>\n";
					}				
							
   				}
   			else
	   			{$txt_combosucursal.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\">" . 
														$filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";}

		    my $query = Std::Query->new( $object->{'CONEXION'});
			
			my $tabla = $filas_sucursales->[$indice_sucursal]{'nombre_db'} . "." 
						. $filas_sucursales->[$indice_sucursal]{'schema_db'} . ".";

			my $cond_var = "";

			if ( $estado_cli eq 'A')
			{
				$cond_var   .= "  AND fecha_inha = '1800-01-01 00:00:00.000' "; 
			}
			
			
		    my $query_stmt  = "";
		    $query_stmt   = "SELECT ID_GVA14 as id_cliente, ".$descrip_cliente." as desc_cliente "; 
		    $query_stmt   .= " FROM  " . $tabla . $Tango::Config::tablaclientes . " "; 
		    $query_stmt   .= " WHERE 1=1 " . $cond_var;
			$query_stmt   .= " ORDER BY RAZON_SOCI ";
			
			 $Std::Config::debugging_digikol->ShowOnDebug('SUCURSAL PM armoComboSucursalesClientes: --> Query clientes:  ' . $query_stmt	  . "<br>");
		
		    $query->querymultiple($query_stmt);
		        
		    my $filas_clientes=$query->getfilas();
		    my $cantfilas_clientes=$query->getcantfilas();
			$Std::Config::debugging_digikol->ShowOnDebug('Cant_clientes -> ' . $cantfilas_clientes . "<br> ");       

		 	$txt_java.="groupCliente[" . $indice_sucursal . "][0]=new Option(\". \",\"0\")\n";
			
		
		    for (my $indice_cliente=0; $indice_cliente<$cantfilas_clientes; $indice_cliente++) 
			{
				#$Std::Config::debugging_digikol->ShowOnDebug('Cant_clientes -> ' . $cantfilas_clientes . "<br> ");       

				$filas_clientes->[$indice_cliente]{'desc_cliente'} =~ s/\"//ig;
				#$Std::Config::debugging_digikol->ShowOnDebug('Cant_clientes -> ' . $cantfilas_clientes . "<br> ");       

	   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
    	    		{
    	    		    	    			
					 if ($filas_clientes->[$indice_cliente]{'id_cliente'} eq $cliente_selected)
        			 	{$txt_combocliente.="<option value=\"" . 
									$filas_clientes->[$indice_cliente]{'id_cliente'} . \" selected>" . 
									$filas_clientes->[$indice_cliente]{'desc_cliente'} . "</option>\n";}
        			 else 
	        			{
							$txt_combocliente.="<option value=\"" . 
									$filas_clientes->[$indice_cliente]{'id_cliente'} . "\"> " . 
									$filas_clientes->[$indice_cliente]{'desc_cliente'} . "</option>\n";
						}
    	    		}
					
					$txt_java.="groupCliente[$indice_sucursal][$indice_cliente+1]=
								new Option(\"$filas_clientes->[$indice_cliente]{'desc_cliente'}\",\"$filas_clientes->[$indice_cliente]{'id_cliente'}\")\n";
					
    	    		       		        		
		    }
    }

	$txt_combosucursal.="</SELECT>\n";
	$txt_combocliente.="</SELECT>\n";

	$txt_java.="var campo_cliente=document." .  $form . "." . $campo_cliente . "\n";
	
	$txt_java.="	function redirectCliente(x,a){\n";
	$txt_java.="		for (m=campo_cliente.options.length-1;m>0;m--)\n";
	$txt_java.="		campo_cliente.options[m]=null\n";
	$txt_java.="		for (i=0;i<groupCliente[x].length;i++){\n";
	$txt_java.="			campo_cliente.options[i]=new Option(groupCliente[x][i].text,groupCliente[x][i].value)\n";
	$txt_java.="		}\n";
	$txt_java.="		campo_cliente.options[0].selected=true\n";
	$txt_java.="		if (a){\n";
	$txt_java.="			document.querySelector('#cliente [value=\"'+a+'\"]').selected = true;\n";
	$txt_java.="		}\n";
	$txt_java.="	}\n";
	$txt_java.="	//-->\n";
	$txt_java.="	</SCRIPT> \n";
	
	if ( $buscador) 
	{
		$txt_combocliente.=" </div>";
	}

	return ($txt_combosucursal, $txt_combocliente,  $txt_java);
}

#Para recargar el cliente y la cuenta bancaria segun la sucursal seleccionada LFS
sub armoComboSucursalesClientesCtaBanco {
	my $object				= shift;
	my $sucursal_selected	= shift;
	my $cliente_selected	= shift;
	my $ctabanco_selected	= shift;
	my $campo_sucursal		= shift;
	my $campo_cliente		= shift;
	my $campo_ctabanco		= shift;
	my $form				= shift;
	my $id_usuario			= shift; 
	my $condicion			= shift;
	my $buscador			= shift;
	my $estado_cli			= shift;
	my $mostrar_regla		= shift;
	
	
	
	#===== Sucursales

    my $query = Std::Query->new( $object->{'CONEXION'});

    my $query_stmt  = "";
    $query_stmt   = "SELECT isuc.* "; 
    $query_stmt   .= " FROM  isa_sucursales isuc, seg_sucursalesusuarios usuc  "; 
	$query_stmt   .= " WHERE isuc.id_sucursal = usuc.id_sucursal ";
	$query_stmt   .= "   AND usuc.id_usuario = '" . $id_usuario . "' ";
	$query_stmt   .= "   " . $condicion;
	$query_stmt   .= " ORDER BY id_sucursal asc ";

	$Std::Config::debugging_digikol->ShowOnDebug('SUCURSAL PM armoComboSucursalesClientes: ' . $query_stmt .  "<br>");
    $query->querymultiple($query_stmt);
        
    my $filas_sucursales	=$query->getfilas();
    my $cantfilas_sucursales=$query->getcantfilas();

	if ($sucursal_selected eq "")
		{$sucursal_selected = $filas_sucursales->[0]{'id_sucursal'};}
		
	my $txt_combosucursal="";
	my $txt_java="";
	my $txt_combocliente="";
	my $txt_comboctabanco="";
	
	if ($buscador)
	{
		$txt_combocliente.="<div class=\"ui-widget\" >";
		$txt_comboctabanco.="<div class=\"ui-widget\" >";
	}	

	##===== Inicializo Combos
	$txt_combosucursal.="<SELECT name=\"" . $campo_sucursal . "\" onChange=\"redirectClienteCtaBanco(this.options.selectedIndex)\">\n";
	$txt_combocliente.="<SELECT id=\"" . $campo_cliente . "\" name=\"" . $campo_cliente . "\">\n";
	$txt_comboctabanco.="<SELECT id=\"" . $campo_ctabanco . "\" name=\"" . $campo_ctabanco . "\">\n";

	##===== Inicializo Script

	$txt_java.="<SCRIPT>\n";
	$txt_java.="	<!--\n";
	$txt_java.="	var groupsClienteCtaBanco=document." .  $form . "." . $campo_sucursal . ".options.length\n";
	$txt_java.="	var groupCliente=new Array(groupsClienteCtaBanco)\n";
	$txt_java.="	var groupCtaBanco=new Array(groupsClienteCtaBanco)\n";
	$txt_java.="	for (i=0; i<groupsClienteCtaBanco; i++){\n";
	$txt_java.="	groupCtaBanco[i]=new Array()\n";
	$txt_java.="	groupCliente[i]=new Array()\n";
	$txt_java.="	}\n";
	
	
    for (my $indice_sucursal=0; $indice_sucursal<$cantfilas_sucursales; $indice_sucursal++) 
	{
   			##Si vino mostrar_regla muestro en los parentesis la regla comercial, sino sigo mostrando el cod_cliente
			my $descrip_cliente = '';
			if ($mostrar_regla)
			{
				$descrip_cliente = "REPLACE(concat(RAZON_SOCI COLLATE Modern_Spanish_CI_AI , ' (' COLLATE
									Modern_Spanish_CI_AI, (select top 1 nombre_regla from  isa_ac_reglas_cab r 
									join isa_ac_clientes c on c.id_cliente = ID_GVA14 
									and c.id_regla = r.id_regla 
									and c.id_sucursal = ".$filas_sucursales->[$indice_sucursal]{'id_sucursal'}."
									where r.fecha_cierre is null
									)COLLATE Modern_Spanish_CI_AI
									, ')' COLLATE Modern_Spanish_CI_AI)COLLATE Modern_Spanish_CI_AI, CHAR(13)+CHAR(10), '')";
			}else{
				$descrip_cliente = "REPLACE((RAZON_SOCI + ' (' + COD_CLIENT COLLATE Modern_Spanish_CI_AI + 		
									')'), CHAR(13)+CHAR(10), '')";
			}	
			
   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
   				{
   					$txt_combosucursal.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\" selected>" . 
											$filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";
		
					if (!$cliente_selected)
		   			 	{$txt_combocliente.="<option value=\"0\"> </option>\n";}
		  			else
		       			{
							### Voy a buscar el registro de este cliente en la tabla que corresponde.
							my $tabla = $filas_sucursales->[$indice_sucursal]{'nombre_db'} . "." 
									. $filas_sucursales->[$indice_sucursal]{'schema_db'} . ".";
									
									
							my $query_stmt  = "";
							$query_stmt   = "SELECT ID_GVA14 as id_cliente,  ".$descrip_cliente."  as desc_cliente "; 
							$query_stmt   .= " FROM  " . $tabla . $Tango::Config::tablaclientes . " "; 
							$query_stmt   .= " WHERE 1=1 " ;
							$query_stmt   .= "  AND ID_GVA14 = " . $cliente_selected ;
							$query_stmt   .= " ORDER BY RAZON_SOCI ";
							my $query_rec = $query->queryrecord($query_stmt);
							$txt_combocliente.="<option value=\"" . $query_rec->{'id_cliente'} . "\">" . 
														 $query_rec->{'desc_cliente'} . "</option>\n";
							####$txt_combocliente.="<option value=\"0\">Cliente Desconocido</option>\n";
					}
					if (!$ctabanco_selected)
		   			 	{$txt_comboctabanco.="<option value=\"0\"> </option>\n";}					
					else
		       			{
							### Voy a buscar el registro de esta cta_banco en la tabla que corresponde.
							my $tabla = $filas_sucursales->[$indice_sucursal]{'nombre_db'} . "." 
									. $filas_sucursales->[$indice_sucursal]{'schema_db'} . ".";
									
							my $query_stmt_cta  = "";
							$query_stmt_cta   = "SELECT CAST(cod_cta AS varchar) as cod_cta,  descripcio "; 
							$query_stmt_cta  .= " FROM  " . $tabla . $Tango::Config::tablates_cuentas . " "; 
							$query_stmt_cta   .= " WHERE 1=1 " ;
							$query_stmt_cta   .= "  AND cod_cta = " . $ctabanco_selected ;
							$query_stmt_cta   .= "  AND id_banco is not null " ;
							
							
							$query_stmt_cta   .= " ORDER BY descripcio ";
								$Std::Config::debugging_digikol->ShowOnDebug('query cod_cta : ' . $query_stmt_cta . '  <br>'); 

							my $query_rec_cta = $query->queryrecord($query_stmt_cta);
							$txt_comboctabanco.="<option value=\"" . $query_rec_cta->{'cod_cta'} . "\">" . 
														 $query_rec_cta->{'descripcio'} . "</option>\n";
					}		
   				}
   			else
	   			{$txt_combosucursal.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\">" . 
														$filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";}

		    my $query = Std::Query->new( $object->{'CONEXION'});
			
			my $tabla = $filas_sucursales->[$indice_sucursal]{'nombre_db'} . "." 
						. $filas_sucursales->[$indice_sucursal]{'schema_db'} . ".";

			my $cond_var = "";

			if ( $estado_cli eq 'A')
			{
				$cond_var   .= "  AND fecha_inha = '1800-01-01 00:00:00.000' "; 
			}
			
			
		    my $query_stmt  = "";
		    $query_stmt   = "SELECT ID_GVA14 as id_cliente, ".$descrip_cliente." as desc_cliente "; 
		    $query_stmt   .= " FROM  " . $tabla . $Tango::Config::tablaclientes . " "; 
		    $query_stmt   .= " WHERE 1=1 " . $cond_var;
			$query_stmt   .= " ORDER BY RAZON_SOCI ";
			
			 $Std::Config::debugging_digikol->ShowOnDebug('SUCURSAL PM armoComboSucursalesClientes: --> Query clientes:  ' . $query_stmt	  . "<br>");
		
		    $query->querymultiple($query_stmt);
		        
		    my $filas_clientes=$query->getfilas();
		    my $cantfilas_clientes=$query->getcantfilas();
			$Std::Config::debugging_digikol->ShowOnDebug('Cant_clientes -> ' . $cantfilas_clientes . "<br> ");       

		 	$txt_java.="groupCliente[" . $indice_sucursal . "][0]=new Option(\". \",\"0\")\n";
			
		
		    for (my $indice_cliente=0; $indice_cliente<$cantfilas_clientes; $indice_cliente++) 
			{
				#$Std::Config::debugging_digikol->ShowOnDebug('Cant_clientes -> ' . $cantfilas_clientes . "<br> ");       

				$filas_clientes->[$indice_cliente]{'desc_cliente'} =~ s/\"//ig;
				#$Std::Config::debugging_digikol->ShowOnDebug('Cant_clientes -> ' . $cantfilas_clientes . "<br> ");       

	   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
    	    		{
    	    		    	    			
					 if ($filas_clientes->[$indice_cliente]{'id_cliente'} eq $cliente_selected)
        			 	{$txt_combocliente.="<option value=\"" . 
									$filas_clientes->[$indice_cliente]{'id_cliente'} . \" selected>" . 
									$filas_clientes->[$indice_cliente]{'desc_cliente'} . "</option>\n";}
        			 else 
	        			{
							$txt_combocliente.="<option value=\"" . 
									$filas_clientes->[$indice_cliente]{'id_cliente'} . "\"> " . 
									$filas_clientes->[$indice_cliente]{'desc_cliente'} . "</option>\n";
						}
    	    		}
					 
					$txt_java.="groupCliente[$indice_sucursal][$indice_cliente+1]=
								new Option(\"$filas_clientes->[$indice_cliente]{'desc_cliente'}\",\"$filas_clientes->[$indice_cliente]{'id_cliente'}\")\n";
					
    	    		       		        		
		    }
			
		    my $query_stmt  = "";
			$query_stmt   = "SELECT CAST(cod_cta AS varchar) as cod_cta,  descripcio "; 
			$query_stmt  .= " FROM  " . $tabla . $Tango::Config::tablates_cuentas . " "; 
			$query_stmt   .= " WHERE 1=1 " ;
			$query_stmt   .= "  AND id_banco is not null " ;
			
			$Std::Config::debugging_digikol->ShowOnDebug('SUCURSAL PM armoComboSucursalesClientes: --> Query cta_banco:  ' . $query_stmt	  . "<br>");
		
		    $query->querymultiple($query_stmt);
		        
		    my $filas_ctabancos=$query->getfilas();
		    my $cantfilas_ctabancos=$query->getcantfilas();
			$Std::Config::debugging_digikol->ShowOnDebug('Cant_ctabancos -> ' . $cantfilas_ctabancos . "<br> ");       

		 	$txt_java.="groupCtaBanco[" . $indice_sucursal . "][0]=new Option(\". \",\"0\")\n";
			
		    for (my $indice_ctabanco=0; $indice_ctabanco<$cantfilas_ctabancos; $indice_ctabanco++) 
			{

				$filas_ctabancos->[$indice_ctabanco]{'descripcio'} =~ s/\"//ig;

	   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
    	    		{
    	    		    	    			
					 if ($filas_ctabancos->[$indice_ctabanco]{'cod_cta'} eq $ctabanco_selected)
        			 	{$txt_comboctabanco.="<option value=\"" . 
									$filas_ctabancos->[$indice_ctabanco]{'cod_cta'} . \" selected>" . 
									$filas_ctabancos->[$indice_ctabanco]{'descripcio'} . "</option>\n";}
        			 else 
	        			{
							$txt_comboctabanco.="<option value=\"" . 
									$filas_ctabancos->[$indice_ctabanco]{'cod_cta'} . "\"> " . 
									$filas_ctabancos->[$indice_ctabanco]{'descripcio'} . "</option>\n";
						}
    	    		}
					
					$txt_java.="groupCtaBanco[$indice_sucursal][$indice_ctabanco+1]=
								new Option(\"$filas_ctabancos->[$indice_ctabanco]{'descripcio'}\",\"$filas_ctabancos->[$indice_ctabanco]{'cod_cta'}\")\n";
					
    	    		       		        		
		    }
    }

	$txt_combosucursal.="</SELECT>\n";
	$txt_combocliente.="</SELECT>\n";
	$txt_comboctabanco	.="</SELECT>\n";

	$txt_java.="var campo_cliente=document." .  $form . "." . $campo_cliente . "\n";
	$txt_java.="var campo_ctabanco=document." .  $form . "." . $campo_ctabanco . "\n";
	
	$txt_java.="	function redirectClienteCtaBanco(x,a){\n";
	$txt_java.="		for (m=campo_cliente.options.length-1;m>0;m--)\n";
	$txt_java.="		campo_cliente.options[m]=null\n";
	$txt_java.="		for (i=0;i<groupCliente[x].length;i++){\n";
	$txt_java.="			campo_cliente.options[i]=new Option(groupCliente[x][i].text,groupCliente[x][i].value)\n";
	$txt_java.="		}\n";
	$txt_java.="		campo_cliente.options[0].selected=true\n";
	$txt_java.="		if (a){\n";
	$txt_java.="			document.querySelector('#cliente [value=\"'+a+'\"]').selected = true;\n";
	$txt_java.="		}\n";
	
	$txt_java.="		for (m=campo_ctabanco.options.length-1;m>0;m--)\n";
	$txt_java.="		campo_ctabanco.options[m]=null\n";
	$txt_java.="		for (i=0;i<groupCtaBanco[x].length;i++){\n";
	$txt_java.="			campo_ctabanco.options[i]=new Option(groupCtaBanco[x][i].text,groupCtaBanco[x][i].value)\n";
	$txt_java.="		}\n";
	$txt_java.="		campo_ctabanco.options[0].selected=true\n";

	$txt_java.="	}\n";
	$txt_java.="	//-->\n";
	$txt_java.="	</SCRIPT> \n";
	
	if ( $buscador) 
	{
		$txt_combocliente.=" </div>";
		$txt_comboctabanco.=" </div>";
	}

	return ($txt_combosucursal, $txt_combocliente, $txt_comboctabanco,  $txt_java);
}
sub armoComboSucursalesReglas {
	my $object				= shift;
	my $sucursal_selected	= shift;
	my $regla_selected		= shift;
	my $campo_sucursal		= shift;
	my $campo_regla			= shift;
	my $form				= shift;
	my $id_usuario			= shift; 
	
	
	
	#===== Sucursales

    my $query = Std::Query->new( $object->{'CONEXION'});

    my $query_stmt  = "";
    $query_stmt   = "SELECT isuc.* "; 
    $query_stmt   .= " FROM  isa_sucursales isuc, seg_sucursalesusuarios usuc  "; 
	$query_stmt   .= " WHERE isuc.id_sucursal = usuc.id_sucursal ";
	$query_stmt   .= "   AND usuc.id_usuario = '" . $id_usuario . "' ";
	$query_stmt   .= " ORDER BY nombre_sucursal ";

	$Std::Config::debugging_digikol->ShowOnDebug('SUCURSAL PM armoComboSucursalesClientes: ' . $query_stmt .  "<br>");
    $query->querymultiple($query_stmt);
        
    my $filas_sucursales	=$query->getfilas();
    my $cantfilas_sucursales=$query->getcantfilas();

	if ($sucursal_selected eq "")
		{$sucursal_selected = $filas_sucursales->[0]{'id_sucursal'};}
		
	my $txt_combosucursal="";
	my $txt_java="";
	my $txt_comboregla="";

	##===== Inicializo Combos
	$txt_combosucursal.="<SELECT name=\"" . $campo_sucursal . "\" onChange=\"redirectRegla(this.options.selectedIndex)\">\n";
	$txt_comboregla.="<SELECT name=\"" . $campo_regla . "\">\n";

	##===== Inicializo Script

	$txt_java.="<SCRIPT>\n";
	$txt_java.="	<!--\n";
	$txt_java.="	var groupsRegla=document." .  $form . "." . $campo_sucursal . ".options.length\n";
	$txt_java.="	var groupRegla=new Array(groupsRegla)\n";
	$txt_java.="	for (i=0; i<groupsRegla; i++)\n";
	$txt_java.="	groupRegla[i]=new Array()\n";
			        			
    for (my $indice_sucursal=0; $indice_sucursal<$cantfilas_sucursales; $indice_sucursal++) 
	{
   			
   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
   				{
   					$txt_combosucursal.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\" selected>" . 
											$filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";
		
					if (!$regla_selected)
		   			 	{$txt_comboregla.="<option value=\"0\" selected>Regla Desconocida</option>\n";}
		  			else
		       			{$txt_comboregla.="<option value=\"0\">CRegla Desconocida</option>\n";}
   				}
   			else
	   			{$txt_combosucursal.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\">" . 
														$filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";}

		    my $query = Std::Query->new( $object->{'CONEXION'});
			
			my $tabla = $filas_sucursales->[$indice_sucursal]{'nombre_db'} . "." 
							. $filas_sucursales->[$indice_sucursal]{'schema_db'} . ".";

			# my $cond_var = "";

			# if ( $form eq 'cotizacion' )
			# {
				# $cond_var   .= "  AND fecha_inha = '1800-01-01 00:00:00.000' "; 
			# }
		    my $query_stmt  = "";
		    $query_stmt   = "SELECT id_regla, nombre_regla "; 
		    $query_stmt   .= " FROM  isa_ac_reglas_cab "; 
		    $query_stmt   .= " WHERE 1=1 ";
			$query_stmt   .= "   AND fecha_cierre = '1900-01-01 00:00:00.000' ";
			$query_stmt   .= " ORDER BY id_regla ";
			
			 $Std::Config::debugging_digikol->ShowOnDebug('SUCURSAL PM armoComboSucursalesReglas: --> Query Reglas:  ' . $query_stmt	  . "<br>");
		
		    $query->querymultiple($query_stmt);
		        
		    my $filas_reglas=$query->getfilas();
		    my $cantfilas_reglas=$query->getcantfilas();
			$Std::Config::debugging_digikol->ShowOnDebug('Cant_Reglas -> ' . $cantfilas_reglas . "<br> ");       

		 	$txt_java.="groupRegla[" . $indice_sucursal . "][0]=new Option(\"Regla desconocida\",\"0\")\n";
			
		
		    for (my $indice_regla=0; $indice_regla<$cantfilas_reglas; $indice_regla++) 
			{
				#$Std::Config::debugging_digikol->ShowOnDebug('Cant_clientes -> ' . $cantfilas_clientes . "<br> ");       

				$filas_reglas->[$indice_regla]{'nombre_regla'} =~ s/\"//ig;
				#$Std::Config::debugging_digikol->ShowOnDebug('Cant_clientes -> ' . $cantfilas_clientes . "<br> ");       

	   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
    	    		{
    	    		    	    			
					 if ($filas_reglas->[$indice_regla]{'id_regla'} eq $regla_selected)
        			 	{$txt_comboregla.="<option value=\"" . 
									$filas_reglas->[$indice_regla]{'id_regla'} . \" selected>" . 
									$filas_reglas->[$indice_regla]{'nombre_regla'} . "</option>\n";}
        			 else 
	        			{
							$txt_comboregla.="<option value=\"" . 
									$filas_reglas->[$indice_regla]{'id_regla'} . "\"> " . 
									$filas_reglas->[$indice_regla]{'nombre_regla'} . "</option>\n";
						}
    	    		}
					
					$txt_java.="groupRegla[$indice_sucursal][$indice_regla+1]=
								new Option(\"$filas_reglas->[$indice_regla]{'nombre_regla'}\",\"
												$filas_reglas->[$indice_regla]{'id_regla'}\")\n";
					
    	    		       		        		
		    }
    }

	$txt_combosucursal.="</SELECT>\n";
	$txt_comboregla.="</SELECT>\n";

	$txt_java.="var temp=document." .  $form . ".id_regla\n";
	
	$txt_java.="	function redirectRegla(x){\n";
	$txt_java.="	for (m=temp.options.length-1;m>0;m--)\n";
	$txt_java.="	temp.options[m]=null\n";
	$txt_java.="	for (i=0;i<groupRegla[x].length;i++){\n";
	$txt_java.="	temp.options[i]=new Option(groupRegla[x][i].text,groupRegla[x][i].value)\n";
	$txt_java.="	}\n";
	$txt_java.="	temp.options[0].selected=true\n";
	$txt_java.="	}\n";
	$txt_java.="	//-->\n";
	$txt_java.="	</SCRIPT> \n";

	return ($txt_combosucursal, $txt_comboregla,  $txt_java);
}

sub armoComboSucursalesProveedores {
	my $object				= shift;
	my $sucursal_selected	= shift;
	my $cliente_selected	= shift;
	my $campo_sucursal		= shift;
	my $campo_cliente		= shift;
	my $form				= shift;
	my $id_usuario			= shift;
	my $on_change			= shift;
	#===== Sucursales

    my $query = Std::Query->new( $object->{'CONEXION'});

    my $query_stmt  = "";
    $query_stmt   = "SELECT * "; 
    $query_stmt   .= " FROM  isa_sucursales isuc, seg_sucursalesusuarios usuc  "; 
	$query_stmt   .= " WHERE isuc.id_sucursal = usuc.id_sucursal ";
	$query_stmt   .= "   AND usuc.id_usuario = '" . $id_usuario . "' ";
	$query_stmt   .= " ORDER BY isuc.id_sucursal ";

    $query->querymultiple($query_stmt);
        
    my $filas_sucursales	=$query->getfilas();
    my $cantfilas_sucursales=$query->getcantfilas();

	if ($sucursal_selected eq "")
		{$sucursal_selected = $filas_sucursales->[0]{'id_sucursal'};}
	
	$Std::Config::debugging_digikol->ShowOnDebug('Sucursal_selected : ' . $sucursal_selected . '<br>');	
	my $txt_combosucursal="";
	my $txt_java="";
	my $txt_comboproveedor="";

	##===== Inicializo Combos
	$txt_combosucursal.="<SELECT name=\"" . $campo_sucursal . "\" onChange=\"redirectProveedor(this.options.selectedIndex)".$on_change."\">\n";
	$txt_comboproveedor.="<SELECT name=\"" . $campo_cliente . "\">\n";

	##===== Inicializo Script

	$txt_java.="<SCRIPT>\n";
	$txt_java.="	<!--\n";
	$txt_java.="	var groupsProveedor=document." .  $form . "." . $campo_sucursal . ".options.length\n";
	$txt_java.="	var groupProveedor=new Array(groupsProveedor)\n";
	$txt_java.="	for (i=0; i<groupsProveedor; i++)\n";
	$txt_java.="	groupProveedor[i]=new Array()\n";
			        			
    for (my $indice_sucursal=0; $indice_sucursal<$cantfilas_sucursales; $indice_sucursal++) 
	{
   			
			
   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
   				{
   					$txt_combosucursal.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\" selected>" . 
											$filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";
		
					if (!$cliente_selected)
		   			 	{$txt_comboproveedor.="<option value=\"0\" selected>Proveedor Desconocido</option>\n";}
		  			else
		       			{$txt_comboproveedor.="<option value=\"0\">Proveedor Desconocido</option>\n";}
   				}
   			else
	   			{$txt_combosucursal.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\">" . 
														$filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";}

		    my $query = Std::Query->new( $object->{'CONEXION'});
			
			my $tabla = $filas_sucursales->[$indice_sucursal]{'nombre_db'} .
						"." . $filas_sucursales->[$indice_sucursal]{'schema_db'} . ".";
						
			my $var_cond = "";
			
			if ( $form eq 'precios' or $form eq 'pag_liscancel' )
			{
				$var_cond = " AND  fecha_inha = '1800-01-01 00:00:00.000' ";
			}
		
		    my $query_stmt  = "";
		    $query_stmt   = "SELECT ID_CPA01 as id_proveedor,  *, ". $Tango::Config::campo_desc_proveedor . " as desc_proveedor "; 
		    $query_stmt   .= " FROM  " . $tabla . $Tango::Config::tablaproveedores . " "; 
		    $query_stmt   .= " WHERE 1=1 " . $var_cond ; 
		    $query_stmt   .= " ORDER BY NOM_PROVEE ";
			
			 $Std::Config::debugging_digikol->ShowOnDebug('Query proveedores: ' . $query_stmt	  . "<br>");
		
		    $query->querymultiple($query_stmt);
		        
		    my $filas_proveedores=$query->getfilas();
		    my $cantfilas_proveedores=$query->getcantfilas();
			$Std::Config::debugging_digikol->ShowOnDebug('Cant_proveedores -> ' . $cantfilas_proveedores . "<br> ");       

		 	$txt_java.="groupProveedor[" . $indice_sucursal . "][0]=new Option(\"Proveedor desconocido\",\"0\")\n";
			
		
		    for (my $indice_proveedor=0; $indice_proveedor<$cantfilas_proveedores; $indice_proveedor++) 
			{
				$filas_proveedores->[$indice_proveedor]{'desc_proveedor'} =~ s/\"//ig;
				#$Std::Config::debugging_digikol->ShowOnDebug('Cant_clientes -> ' . $cantfilas_clientes . "<br> ");       

	   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
    	    		{
    	    		    	    			
					 if ($filas_proveedores->[$indice_proveedor]{'id_proveedor'} eq $cliente_selected)
        			 	{$txt_comboproveedor.="<option value=\"" . 
									$filas_proveedores->[$indice_proveedor]{'id_proveedor'} . \" selected>" . 
									$filas_proveedores->[$indice_proveedor]{'desc_proveedor'} . "</option>\n";}
        			 else 
	        			{
							$txt_comboproveedor.="<option value=\"" . 
									$filas_proveedores->[$indice_proveedor]{'id_proveedor'} . "\"> " . 
									$filas_proveedores->[$indice_proveedor]{'desc_proveedor'} . "</option>\n";
						}
    	    		}
					
					$txt_java.="groupProveedor[$indice_sucursal][$indice_proveedor+1]=
								new Option(\"$filas_proveedores->[$indice_proveedor]{'desc_proveedor'}\",\"$filas_proveedores->[$indice_proveedor]{'id_proveedor'}\")\n";
					
    	    		       		        		
		    }
    }

	$txt_combosucursal.="</SELECT>\n";
	$txt_comboproveedor.="</SELECT>\n";
	 
	
	

	$txt_java.=" var temp=document." .  $form . ".proveedor\n";
	
	$txt_java.="	function redirectProveedor(x){\n";
	$txt_java.="	for (m=temp.options.length-1;m>0;m--)\n";
	$txt_java.="	temp.options[m]=null\n";
	$txt_java.="	for (i=0;i<groupProveedor[x].length;i++){\n";
	$txt_java.="	temp.options[i]=new Option(groupProveedor[x][i].text,groupProveedor[x][i].value)\n";
	$txt_java.="	}\n";
	# $txt_java.="    alert ( 'prov: ' + p); \n";
	# $txt_java.="    if ( p && p > 0 ) { \n";
	# $txt_java.="			temp.options[172].selected=true\n";
	# $txt_java.="		} else { \n";
	# $txt_java.="			temp.options[0].selected=true\n";
	# $txt_java.="		}\n";\
	$txt_java.="	temp.options[0].selected=true\n";
	$txt_java.="	}\n";
	##$txt_java.="    alert ( 'Sucursal: ' + document.getElementsByName(\"" . $campo_sucursal . "\")[0].options.selectedIndex);";
	#$txt_java.="    redirectProveedor(document.getElementsByName(\"" . $campo_sucursal . "\")[0].options.selectedIndex);\n";
	$txt_java.="	//-->\n";
	$txt_java.="	</SCRIPT> \n";
	
	my $onload ="redirectProveedor(document." . $form. "." . $campo_sucursal . ".selectedIndex)";
	

	return ($txt_combosucursal, $txt_comboproveedor,  $txt_java, $onload);
}

sub armoComboSucursalTipoProvee {
	my $object				= shift;
	my $sucursal_selected	= shift;
	my $cliente_selected	= shift;
	my $campo_sucursal		= shift;
	my $campo_cliente		= shift;
	my $form				= shift;
	my $id_usuario			= shift;
	
	#===== Sucursales

    my $query = Std::Query->new( $object->{'CONEXION'});

    my $query_stmt  = "";
    $query_stmt   = "SELECT * "; 
    $query_stmt   .= " FROM  isa_sucursales isuc, seg_sucursalesusuarios usuc  "; 
	$query_stmt   .= " WHERE isuc.id_sucursal = usuc.id_sucursal ";
	$query_stmt   .= "   AND usuc.id_usuario = '" . $id_usuario . "' ";
	$query_stmt   .= " ORDER BY isuc.id_sucursal ";

    $query->querymultiple($query_stmt);
        
    my $filas_sucursales	=$query->getfilas();
    my $cantfilas_sucursales=$query->getcantfilas();

	if ($sucursal_selected eq "")
		{$sucursal_selected = $filas_sucursales->[0]{'id_sucursal'};}
	
	$Std::Config::debugging_digikol->ShowOnDebug('Sucursal_selected : ' . $sucursal_selected . '<br>');	
	my $txt_combosucursal="";
	my $txt_java="";
	my $txt_comboproveedor="";

	##===== Inicializo Combos
	$txt_combosucursal.="<SELECT name=\"" . $campo_sucursal . "\" onChange=\"redirectProveedor(this.options.selectedIndex)\">\n";
	$txt_comboproveedor.="<SELECT name=\"" . $campo_cliente . "\">\n";

	##===== Inicializo Script

	$txt_java.="<SCRIPT>\n";
	$txt_java.="	<!--\n";
	$txt_java.="	var groupsProveedor=document." . $form . "." . $campo_sucursal . ".options.length\n";
	$txt_java.="	var groupProveedor=new Array(groupsProveedor)\n";
	$txt_java.="	for (i=0; i<groupsProveedor; i++)\n";
	$txt_java.="	groupProveedor[i]=new Array()\n";
			        			
    for (my $indice_sucursal=0; $indice_sucursal<$cantfilas_sucursales; $indice_sucursal++) 
	{
   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
   				{
   					$txt_combosucursal.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\" selected>" . 
											$filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";
		
					if (!$cliente_selected)
		   			 	{$txt_comboproveedor.="<option value=\"\" selected>Tipo de Proveedor Desconocido</option>\n";}
		  			else
		       			{$txt_comboproveedor.="<option value=\"\">Tipo de Proveedor Desconocido</option>\n";}
   				}
   			else
	   			{$txt_combosucursal.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\">" . 
														$filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";}

		    my $query = Std::Query->new( $object->{'CONEXION'});
			
			my $tabla = $filas_sucursales->[$indice_sucursal]{'nombre_db'} .
						"." . $filas_sucursales->[$indice_sucursal]{'schema_db'} . ".";
		
		    my $query_stmt  = "";
		    $query_stmt   = "SELECT COD_RUBRO, DESC_RUBRO  "; 
		    $query_stmt   .= " FROM  " . $tabla . $Tango::Config::tablarubros . " "; 
		    $query_stmt   .= " WHERE 1=1 " ; 
			$query_stmt   .= " AND AFECTA_CP = 1 " ; 
			$query_stmt   .= " AND AFECTA_GV = 0 " ; 
			$query_stmt   .= " ORDER BY DESC_RUBRO ";
			
			$Std::Config::debugging_digikol->ShowOnDebug('Query proveedores: ' . $query_stmt	  . "<br>");
		
		    $query->querymultiple($query_stmt);
		        
		    my $filas_proveedores=$query->getfilas();
		    my $cantfilas_proveedores=$query->getcantfilas();
			$Std::Config::debugging_digikol->ShowOnDebug('Cant_proveedores -> ' . $cantfilas_proveedores . "<br> ");       

		 	$txt_java.="groupProveedor[" . $indice_sucursal . "][0]=new Option(\"Tipo de Proveedor desconocido\",\"\")\n";
			
		
		    for (my $indice_proveedor=0; $indice_proveedor<$cantfilas_proveedores; $indice_proveedor++) 
			{
				$filas_proveedores->[$indice_proveedor]{'DESC_RUBRO'} =~ s/\"//ig;    

	   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
    	    		{
    	    		    	    			
					 if ($filas_proveedores->[$indice_proveedor]{'COD_RUBRO'} eq $cliente_selected)
        			 	{$txt_comboproveedor.="<option value=\"" . 
									$filas_proveedores->[$indice_proveedor]{'COD_RUBRO'} . \" selected>" . 
									$filas_proveedores->[$indice_proveedor]{'DESC_RUBRO'} . "</option>\n";}
        			 else 
	        			{
							$txt_comboproveedor.="<option value=\"" . 
									$filas_proveedores->[$indice_proveedor]{'COD_RUBRO'} . "\"> " . 
									$filas_proveedores->[$indice_proveedor]{'DESC_RUBRO'} . "</option>\n";
						}
    	    		}
					
					$txt_java.="groupProveedor[$indice_sucursal][$indice_proveedor+1]=
								new Option(\"$filas_proveedores->[$indice_proveedor]{'DESC_RUBRO'}\",\"$filas_proveedores->[$indice_proveedor]{'COD_RUBRO'}\")\n";
					
    	    		       		        		
		    }
    }

	$txt_combosucursal.="</SELECT>\n";
	$txt_comboproveedor.="</SELECT>\n";
	 
	$txt_java.=" var temp=document." .  $form . "." . $campo_cliente  . " \n";
	$txt_java.="	function redirectProveedor(x){\n";
	$txt_java.="	for (m=temp.options.length-1;m>0;m--)\n";
	$txt_java.="	temp.options[m]=null\n";
	$txt_java.="	for (i=0;i<groupProveedor[x].length;i++){\n";
	$txt_java.="	temp.options[i]=new Option(groupProveedor[x][i].text,groupProveedor[x][i].value)\n";
	$txt_java.="	}\n";
	$txt_java.="	temp.options[0].selected=true\n";
	$txt_java.="	}\n";
	$txt_java.="	//-->\n";
	$txt_java.="	</SCRIPT> \n";
	
	my $onload ="redirectProveedor(document." . $form. "." . $campo_sucursal . ".selectedIndex)";
	

	return ($txt_combosucursal, $txt_comboproveedor,  $txt_java, $onload);
}

sub armoComboSucursalesOperacionesProve {

	my $object				= shift;							
	my $sucursal_selected	= shift;
	my $operacion_selected	= shift;
	my $proveedor_selected	= shift;
	my $campo_sucursal		= shift;
	my $campo_operacion		= shift;
	my $campo_proveedor		= shift;
	my $form				= shift;
	my $id_usuario			= shift;
	my $orden_operacion		= shift;
	my $multiple			= shift;
	my $lineas				= shift;
		

	#===== SUCURSALES
	
	$Std::Config::debugging_digikol->ShowOnDebug('armoComboSucursalesOperacionesProve <br>');  

    my $query = Std::Query->new( $object->{'CONEXION'});

    my $query_stmt  = "";
    $query_stmt   = "SELECT * "; 
    $query_stmt   .= " FROM  isa_sucursales isuc, seg_sucursalesusuarios usuc  "; 
	$query_stmt   .= " WHERE isuc.id_sucursal = usuc.id_sucursal ";
	$query_stmt   .= "   AND usuc.id_usuario = '" . $id_usuario . "' ";
	$query_stmt   .= "   AND isuc.id_sucursal IN  (1, 7 ,10)  ";
	$query_stmt   .= " ORDER BY isuc.id_sucursal ";

	$Std::Config::debugging_digikol->ShowOnDebug('armoComboSucursalesOperacionesProve - SUCURSALES : '	. $query_stmt . '  <br>');  
    $query->querymultiple($query_stmt);
        
    my $filas_sucursales=$query->getfilas();
    my $cantfilas_sucursales=$query->getcantfilas();

	if ($sucursal_selected eq "")
		{$sucursal_selected = $filas_sucursales->[0]{'id_sucursal'};}
		
	$Std::Config::debugging_digikol->ShowOnDebug('armoComboSucursalesOperacionesProve - Sucursal Selected : ' . $sucursal_selected );
		
	my $txt_combosucursales="";
	my $txt_combooperaciones="";
	my $txt_comboproveedores="";
	my $txt_java		="";
	my $txt_multiple 	= "";
	my $txt_size		= "";

	if ( $multiple eq 'Y')
		{ $txt_multiple = 'multiple'; }
		
	if ( $lineas )	
		{ $txt_size 	= "size=\"20\""; }
		
	
	##===== Inicializo Combos
	$txt_combosucursales	.="<SELECT name=\""   . $campo_sucursal . "\" onChange=\"redirect(this.options.selectedIndex)\">\n";
	$txt_combooperaciones	.="\n<SELECT name=\"" . $campo_operacion . "\" id=\"" . $campo_operacion . "\"  " .  $txt_size . " " . $txt_multiple . ">\n";
	$txt_comboproveedores	.="\n<SELECT name=\"" . $campo_proveedor . "\" id=\"" . $campo_proveedor . "\" >\n";;
	

	$txt_java.="<SCRIPT>\n";
	$txt_java.="	<!--\n";
	$txt_java.="	var groups=document." . $form . "." . $campo_sucursal . ".options.length\n";
	$txt_java.="	var groupsprovs=document." . $form . "." . $campo_proveedor . ".options.length\n";
	### Defino un grupo para los operaciones.																							  
	$txt_java.="	var groupOperaciones=new Array(groups)\n";
	$txt_java.="	for (i=0; i<groups; i++)\n";
	$txt_java.="	groupOperaciones[i]=new Array()\n";
	### Defino un grupo para los proveedores.
	$txt_java.="	var group=new Array(groupsprovs)\n";
	$txt_java.="	for (i=0; i<groupsprovs; i++)\n";
	$txt_java.="	group[i]=new Array()\n";
			        			
    for (my $indice_sucursal=0; $indice_sucursal<$cantfilas_sucursales; $indice_sucursal++) {
   			
   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
   			{
												   
   					$txt_combosucursales.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\" selected>
												" . $filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";

					# Para combo operaciones
					# if (!$operacion_selected)
		   			 	# {$txt_combooperaciones.="<option value=\"0\" selected> </option>\n";}
		  			# else
		       			$txt_combooperaciones.="<option value=\"0\"> </option>\n";
					# Para combo proveedores	
					# if (!$proveedor_selected)
		 
		   			 	# {$txt_comboproveedores.="<option value=\"0\" selected> </option>\n";}
		  			# else
		       			$txt_comboproveedores.="<option value=\"0\"> </option>\n";
   			}
   			else
			{
					$txt_combosucursales.="<option value=\"" 	. $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\">" 
															. $filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";
			}


			my $tabla = $filas_sucursales->[$indice_sucursal]{'nombre_db'} .
						"." . $filas_sucursales->[$indice_sucursal]{'schema_db'} . ".";

		  		    
			# Grupo Operaciones
			#my $query_ope  = "";
		    #$query_ope.="SELECT ";
			#$query_ope.=" oc.nro_ext_operacion id_operacion, bu.nombre nombre_operacion";
			#$query_ope.=" FROM isa_operaciones_cab oc" ;
			#$query_ope.=" INNER JOIN isa_buques bu ON bu.id_buque = oc.id_buque ";
			#$query_ope.=" WHERE oc.id_sucursal = '" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "'";
			#$query_ope.=" AND oc.nro_ext_operacion <> ''";
			#$query_ope.=" ORDER BY id_operacion DESC";



	 		my $query_ope ="";
			$query_ope.=" SELECT";
			$query_ope.="     " . $Tango::Config::campo_id_operacion . " id_operacion,REPLACE((REPLACE( " . $Tango::Config::campo_desc_operacion . ", CHAR(13)+CHAR(10), '')), CHAR(39), '') nombre_operacion ";
			$query_ope.=" FROM " . $tabla . $Tango::Config::tablaoperaciones."
			where 
			(cod_clasif LIKE 'A%' OR 
			cod_clasif LIKE 'O%' OR 
			cod_clasif LIKE 'V%' OR 
			cod_clasif LIKE 'C%' OR 
			cod_clasif LIKE 'D%' OR 
			cod_clasif LIKE 'T%' OR 
			cod_clasif LIKE 'L%' OR 
			cod_clasif LIKE 'I%' OR 
			cod_clasif LIKE 'N%' OR 
			cod_clasif LIKE 'G%' OR 
			cod_clasif LIKE 'U%' OR 
			cod_clasif LIKE 'H%' OR 
			cod_clasif LIKE 'S%' OR 
			cod_clasif LIKE 'M%') 

			OR 

			cod_clasif = '888899'
			
			OR 

			cod_clasif = '0A0000'

			OR 

			(cod_clasif LIKE '[0-9]%' AND 
			RIGHT(cod_clasif, 2) >= '23')
			" ;			
			if ( $sucursal_selected == '7' )
			{
				##$query_ope.=" WHERE COD_CLASIF LIKE 'N%' ";
			}
			if ( $orden_operacion eq "buque")
				{ $query_ope.=" ORDER BY nombre_operacion ASC ";}
			else 	
				{ $query_ope.=" ORDER BY id_operacion DESC ";}

				$Std::Config::debugging_digikol->ShowOnDebug('QUERY OPERACIONES: ' . $query_ope . '  <br>');  
		    my $queryOperaciones = Std::Query->new( $object->{'CONEXION'});
		    $queryOperaciones->querymultiple($query_ope);

		    my $filas_operaciones     =$queryOperaciones->getfilas();
		    my $cantfilas_operaciones =$queryOperaciones->getcantfilas();

		    $txt_java.="groupOperaciones[$indice_sucursal][0]=new Option(\" \",\"0\")\n";
			
					
		    for (my $indice_ope=0; $indice_ope<$cantfilas_operaciones; $indice_ope++) 
			{
			
	   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
    	    		{
    	    		 # $Std::Config::debugging_digikol->ShowOnDebug('Query Operaciones: ' . 
									# $filas_operaciones->[$indice_ope]{'id_operacion'} . " eq " . $operacion_selected  . "<br>");
    	    			
					 # if ($filas_operaciones->[$indice_ope]{'id_operacion'} eq $operacion_selected)
        			 	# {$txt_combooperaciones.="<option value=\"" . 
									# $filas_operaciones->[$indice_ope]{'id_operacion'} . "\" selected>" . 
													# $filas_operaciones->[$indice_ope]{'nombre_operacion'} . "</option>\n";}
        			 # else
	        			#{
						$txt_combooperaciones.="<option value=\"" . 
						$filas_operaciones->[$indice_ope]{'id_operacion'} . "\">". 
						$filas_operaciones->[$indice_ope]{'id_operacion'} . '-' . $filas_operaciones->[$indice_ope]{'nombre_operacion'} . "</option>\n";
						#}
    	    		}

    	    		$txt_java.="groupOperaciones[$indice_sucursal][$indice_ope+1]=new Option(\"" . 
									$filas_operaciones->[$indice_ope]{'id_operacion'} . '-' . $filas_operaciones->[$indice_ope]{'nombre_operacion'}  . "\",\"" . 
												$filas_operaciones->[$indice_ope]{'id_operacion'} . "\")\n";
    	    }		
    		        		
			# Grupo Proveedores
			my $query_stmt  = "";
			$query_stmt   = "SELECT ID_CPA01 as id_proveedor,  *, REPLACE ( (REPLACE( NOM_PROVEE, CHAR(39), '')), CHAR(44), '' ) as desc_proveedor "; 
			$query_stmt   .= " FROM  " .  $filas_sucursales->[$indice_sucursal]{'nombre_db'} .'.dbo.'. $Tango::Config::tablaproveedores . " "; 
			$query_stmt   .= " WHERE 1=1 "; 
			$query_stmt   .= " ORDER BY NOM_PROVEE ";
						
			$Std::Config::debugging_digikol->ShowOnDebug('QUERY PROVEEDORES: ' . $query_stmt . '  <br>');  
			my $queryProvee = Std::Query->new( $object->{'CONEXION'});
			$queryProvee->querymultiple($query_stmt);
			       
			my $filas_provee     =$queryProvee->getfilas();
			my $cantfilas_provee =$queryProvee->getcantfilas();

			$txt_java.="group[$indice_sucursal][0]=new Option(\" \",\"0\")\n";
								
			for (my $indice_provee=0; $indice_provee<$cantfilas_provee; $indice_provee++) {
				
		   		if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
	    	    	{
	    	    		 ###$Std::Config::debugging_digikol->ShowOnDebug('Query proveedor: ' . $filas_provee->[$indice_provee]{'id_proveedor'} . " eq " . $proveedor_selected  . "<br>");
	    	    			
						 # if ($filas_provee->[$indice_provee]{'id_proveedor'} eq $proveedor_selected)
	        			 	# {$txt_comboproveedores.="<option value=\"" . 
										# $filas_provee->[$indice_provee]{'id_proveedor'} . "\" selected>" . $filas_provee->[$indice_provee]{'nombre_proveedor'} . "</option>\n";}
	        			 # else
		        		 #	{
						$txt_comboproveedores.="<option value=\"" . 
							$filas_provee->[$indice_provee]{'id_proveedor'} . "\">". 
							$filas_provee->[$indice_provee]{'desc_proveedor'} . "</option>\n";
						##	}
	    	    	}
	    	    		        		        		
				 	$txt_java.="group[$indice_sucursal][$indice_provee+1]=new Option(\"" . 
										$filas_provee->[$indice_provee]{'desc_proveedor'} . "\",\"" . 
												$filas_provee->[$indice_provee]{'id_proveedor'} . "\")\n";
			    }
    }
    			
	$txt_combosucursales	.="</SELECT>\n";
	$txt_combooperaciones	.="</SELECT>\n" ;
	$txt_comboproveedores	.="</SELECT>\n" ;

	$txt_java.="var temp=document." . $form . "." . $campo_operacion . "\n";
	$txt_java.="var temp_provee=document." . $form . "." . $campo_proveedor . "\n";
	
	$txt_java.="	function redirect(x){\n";
	$txt_java.="		// Operaciones \n";
	$txt_java.="		for (m=temp.options.length-1;m>0;m--)\n";
	$txt_java.="			temp.options[m]=null\n";
	$txt_java.="		for (i=0;i<groupOperaciones[x].length;i++){\n";
	$txt_java.="			temp.options[i]=new Option(groupOperaciones[x][i].text,groupOperaciones[x][i].value)\n";
	$txt_java.="		}\n";
	$txt_java.="		temp.options[0].selected=true\n";
 
				   
																		  												
	$txt_java.="		// Proveedores \n";
	$txt_java.="		for (m=temp_provee.options.length-1;m>0;m--)\n";
	$txt_java.="			temp_provee.options[m]=null\n";
	$txt_java.="		for (i=0;i<group[x].length;i++){\n";
	$txt_java.="			temp_provee.options[i]=new Option(group[x][i].text   \n";
	$txt_java.="			                                 ,group[x][i].value) \n";
	$txt_java.="		}\n";
	$txt_java.="		temp_provee.options[0].selected=true\n";
	$txt_java.="	}\n";
	$txt_java.="	//-->\n";
	$txt_java.="	</SCRIPT> \n";

	
	return ($txt_combosucursales,  $txt_combooperaciones, $txt_comboproveedores, $txt_java);
}

sub armoComboSucursalesOperacionesProveAprob {

	my $object				= shift;							
	my $sucursal_selected	= shift;
	my $operacion_selected	= shift;
	my $proveedor_selected	= shift;
	my $campo_sucursal		= shift;
	my $campo_operacion		= shift;
	my $campo_proveedor		= shift;
	my $form				= shift;
	my $id_usuario			= shift;
	my $orden_operacion		= shift;
	my $multiple			= shift;
	my $lineas				= shift;
		

	#===== SUCURSALES
	
	$Std::Config::debugging_digikol->ShowOnDebug('armoComboSucursalesOperacionesProve <br>');  

    my $query = Std::Query->new( $object->{'CONEXION'});

    my $query_stmt  = "";
    $query_stmt   = "SELECT * "; 
    $query_stmt   .= " FROM  isa_sucursales isuc, seg_sucursalesusuarios usuc  "; 
	$query_stmt   .= " WHERE isuc.id_sucursal = usuc.id_sucursal ";
	$query_stmt   .= "   AND usuc.id_usuario = '" . $id_usuario . "' ";
	$query_stmt   .= "   AND isuc.id_sucursal IN ( 1, 7, 8,10 )  ";
	$query_stmt   .= " ORDER BY isuc.id_sucursal ";

	$Std::Config::debugging_digikol->ShowOnDebug('armoComboSucursalesOperacionesProve - SUCURSALES : '	. $query_stmt . '  <br>');  
    $query->querymultiple($query_stmt);
        
    my $filas_sucursales=$query->getfilas();
    my $cantfilas_sucursales=$query->getcantfilas();

	if ($sucursal_selected eq "")
		{$sucursal_selected = $filas_sucursales->[0]{'id_sucursal'};}
		
	$Std::Config::debugging_digikol->ShowOnDebug('armoComboSucursalesOperacionesProve - Sucursal Selected : ' . $sucursal_selected );
		
	my $txt_combosucursales="";
	my $txt_combooperaciones="";
	my $txt_comboproveedores="";
	my $txt_java		="";
	my $txt_multiple 	= "";
	my $txt_size		= "";

	if ( $multiple eq 'Y')
		{ $txt_multiple = 'multiple'; }
		
	if ( $lineas )	
		{ $txt_size 	= "size=\"20\""; }
		
	
	##===== Inicializo Combos
	$txt_combosucursales	.="<SELECT name=\""   . $campo_sucursal . "\" onChange=\"redirect(this.options.selectedIndex)\">\n";
	$txt_combooperaciones	.="\n<SELECT name=\"" . $campo_operacion . "\" id=\"" . $campo_operacion . "\"  " .  $txt_size . " " . $txt_multiple . ">\n";
	$txt_comboproveedores	.="\n<SELECT name=\"" . $campo_proveedor . "\" id=\"" . $campo_proveedor . "\" >\n";;
	

	$txt_java.="<SCRIPT>\n";
	$txt_java.="	<!--\n";
	$txt_java.="	var groups=document." . $form . "." . $campo_sucursal . ".options.length\n";
	$txt_java.="	var groupsprovs=document." . $form . "." . $campo_proveedor . ".options.length\n";
	### Defino un grupo para los operaciones.																							  
	$txt_java.="	var groupOperaciones=new Array(groups)\n";
	$txt_java.="	for (i=0; i<groups; i++)\n";
	$txt_java.="	groupOperaciones[i]=new Array()\n";
	### Defino un grupo para los proveedores.
	$txt_java.="	var group=new Array(groupsprovs)\n";
	$txt_java.="	for (i=0; i<groupsprovs; i++)\n";
	$txt_java.="	group[i]=new Array()\n";
			        			
    for (my $indice_sucursal=0; $indice_sucursal<$cantfilas_sucursales; $indice_sucursal++) {
   			
   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
   			{
												   
   					$txt_combosucursales.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\" selected>
												" . $filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";

					# Para combo operaciones
					# if (!$operacion_selected)
		   			 	# {$txt_combooperaciones.="<option value=\"0\" selected> </option>\n";}
		  			# else
		       			$txt_combooperaciones.="<option value=\"0\"> </option>\n";
					# Para combo proveedores	
					# if (!$proveedor_selected)
		 
		   			 	# {$txt_comboproveedores.="<option value=\"0\" selected> </option>\n";}
		  			# else
		       			$txt_comboproveedores.="<option value=\"0\"> </option>\n";
   			}
   			else
			{
					$txt_combosucursales.="<option value=\"" 	. $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\">" 
															. $filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";
			}


			my $tabla = $filas_sucursales->[$indice_sucursal]{'nombre_db'} .
						"." . $filas_sucursales->[$indice_sucursal]{'schema_db'} . ".";

		  		    
			# Grupo Operaciones
			#my $query_ope  = "";
		    #$query_ope.="SELECT ";
			#$query_ope.=" oc.nro_ext_operacion id_operacion, bu.nombre nombre_operacion";
			#$query_ope.=" FROM isa_operaciones_cab oc" ;
			#$query_ope.=" INNER JOIN isa_buques bu ON bu.id_buque = oc.id_buque ";
			#$query_ope.=" WHERE oc.id_sucursal = '" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "'";
			#$query_ope.=" AND oc.nro_ext_operacion <> ''";
			#$query_ope.=" ORDER BY id_operacion DESC";



	 		my $query_ope ="";
			$query_ope.=" SELECT";
			$query_ope.="     " . $Tango::Config::campo_id_operacion . " id_operacion,REPLACE((REPLACE( " . $Tango::Config::campo_desc_operacion . ", CHAR(13)+CHAR(10), '')), CHAR(39), '') nombre_operacion ";
			$query_ope.=" FROM " . $tabla . $Tango::Config::tablaoperaciones."
			where 
			(cod_clasif LIKE 'A%' OR 
			cod_clasif LIKE 'O%' OR 
			cod_clasif LIKE 'V%' OR 
			cod_clasif LIKE 'C%' OR 
			cod_clasif LIKE 'D%' OR 
			cod_clasif LIKE 'T%' OR 
			cod_clasif LIKE 'L%' OR 
			cod_clasif LIKE 'I%' OR 
			cod_clasif LIKE 'N%' OR 
			cod_clasif LIKE 'G%' OR 
			cod_clasif LIKE 'U%' OR 
			cod_clasif LIKE 'H%' OR 
			cod_clasif LIKE 'S%' OR 
			cod_clasif LIKE 'M%') 

			OR 

			cod_clasif = '888899'
			
			OR 

			cod_clasif = '0A0000'

			OR 

			(cod_clasif LIKE '[0-9]%' AND 
			RIGHT(cod_clasif, 2) >= '23')
			" ;	
			if ( $sucursal_selected == '7' )
			{
				##$query_ope.=" WHERE COD_CLASIF LIKE 'N%' ";
			}
			if ( $orden_operacion eq "buque")
				{ $query_ope.=" ORDER BY nombre_operacion ASC ";}
			else 	
				{ $query_ope.=" ORDER BY id_operacion DESC ";}

				$Std::Config::debugging_digikol->ShowOnDebug('QUERY OPERACIONES: ' . $query_ope . '  <br>');  
		    my $queryOperaciones = Std::Query->new( $object->{'CONEXION'});
		    $queryOperaciones->querymultiple($query_ope);

		    my $filas_operaciones     =$queryOperaciones->getfilas();
		    my $cantfilas_operaciones =$queryOperaciones->getcantfilas();

		    $txt_java.="groupOperaciones[$indice_sucursal][0]=new Option(\" \",\"0\")\n";
			
					
		    for (my $indice_ope=0; $indice_ope<$cantfilas_operaciones; $indice_ope++) 
			{
			
	   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
    	    		{
    	    		 # $Std::Config::debugging_digikol->ShowOnDebug('Query Operaciones: ' . 
									# $filas_operaciones->[$indice_ope]{'id_operacion'} . " eq " . $operacion_selected  . "<br>");
    	    			
					 # if ($filas_operaciones->[$indice_ope]{'id_operacion'} eq $operacion_selected)
        			 	# {$txt_combooperaciones.="<option value=\"" . 
									# $filas_operaciones->[$indice_ope]{'id_operacion'} . "\" selected>" . 
													# $filas_operaciones->[$indice_ope]{'nombre_operacion'} . "</option>\n";}
        			 # else
	        			#{
						$txt_combooperaciones.="<option value=\"" . 
						$filas_operaciones->[$indice_ope]{'id_operacion'} . "\">". 
						$filas_operaciones->[$indice_ope]{'id_operacion'} . '-' . $filas_operaciones->[$indice_ope]{'nombre_operacion'} . "</option>\n";
						#}
    	    		}

    	    		$txt_java.="groupOperaciones[$indice_sucursal][$indice_ope+1]=new Option(\"" . 
									$filas_operaciones->[$indice_ope]{'id_operacion'} . '-' . $filas_operaciones->[$indice_ope]{'nombre_operacion'}  . "\",\"" . 
												$filas_operaciones->[$indice_ope]{'id_operacion'} . "\")\n";
    	    }		
    		        		
			# Grupo Proveedores
			my $query_stmt  = "";
			$query_stmt   = "SELECT ID_CPA01 as id_proveedor,  *, REPLACE ( (REPLACE( NOM_PROVEE, CHAR(39), '')), CHAR(44), '' ) as desc_proveedor "; 
			$query_stmt   .= " FROM  " .  $filas_sucursales->[$indice_sucursal]{'nombre_db'} .'.dbo.'. $Tango::Config::tablaproveedores . " "; 
			$query_stmt   .= " WHERE 1=1 "; 
			$query_stmt   .= " ORDER BY NOM_PROVEE ";
						
			$Std::Config::debugging_digikol->ShowOnDebug('QUERY PROVEEDORES: ' . $query_stmt . '  <br>');  
			my $queryProvee = Std::Query->new( $object->{'CONEXION'});
			$queryProvee->querymultiple($query_stmt);
			       
			my $filas_provee     =$queryProvee->getfilas();
			my $cantfilas_provee =$queryProvee->getcantfilas();

			$txt_java.="group[$indice_sucursal][0]=new Option(\" \",\"0\")\n";
								
			for (my $indice_provee=0; $indice_provee<$cantfilas_provee; $indice_provee++) {
				
		   		if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
	    	    	{
	    	    		 ###$Std::Config::debugging_digikol->ShowOnDebug('Query proveedor: ' . $filas_provee->[$indice_provee]{'id_proveedor'} . " eq " . $proveedor_selected  . "<br>");
	    	    			
						 # if ($filas_provee->[$indice_provee]{'id_proveedor'} eq $proveedor_selected)
	        			 	# {$txt_comboproveedores.="<option value=\"" . 
										# $filas_provee->[$indice_provee]{'id_proveedor'} . "\" selected>" . $filas_provee->[$indice_provee]{'nombre_proveedor'} . "</option>\n";}
	        			 # else
		        		 #	{
						$txt_comboproveedores.="<option value=\"" . 
							$filas_provee->[$indice_provee]{'id_proveedor'} . "\">". 
							$filas_provee->[$indice_provee]{'desc_proveedor'} . "</option>\n";
						##	}
	    	    	}
	    	    		        		        		
				 	$txt_java.="group[$indice_sucursal][$indice_provee+1]=new Option(\"" . 
										$filas_provee->[$indice_provee]{'desc_proveedor'} . "\",\"" . 
												$filas_provee->[$indice_provee]{'id_proveedor'} . "\")\n";
			    }
    }
    			
	$txt_combosucursales	.="</SELECT>\n";
	$txt_combooperaciones	.="</SELECT>\n" ;
	$txt_comboproveedores	.="</SELECT>\n" ;

	$txt_java.="var temp=document." . $form . "." . $campo_operacion . "\n";
	$txt_java.="var temp_provee=document." . $form . "." . $campo_proveedor . "\n";
	
	$txt_java.="	function redirect(x){\n";
	$txt_java.="		// Operaciones \n";
	$txt_java.="		for (m=temp.options.length-1;m>0;m--)\n";
	$txt_java.="			temp.options[m]=null\n";
	$txt_java.="		for (i=0;i<groupOperaciones[x].length;i++){\n";
	$txt_java.="			temp.options[i]=new Option(groupOperaciones[x][i].text,groupOperaciones[x][i].value)\n";
	$txt_java.="		}\n";
	$txt_java.="		temp.options[0].selected=true\n";
 
				   
																		  												
	$txt_java.="		// Proveedores \n";
	$txt_java.="		for (m=temp_provee.options.length-1;m>0;m--)\n";
	$txt_java.="			temp_provee.options[m]=null\n";
	$txt_java.="		for (i=0;i<group[x].length;i++){\n";
	$txt_java.="			temp_provee.options[i]=new Option(group[x][i].text   \n";
	$txt_java.="			                                 ,group[x][i].value) \n";
	$txt_java.="		}\n";
	$txt_java.="		temp_provee.options[0].selected=true\n";
	$txt_java.="	}\n";
	$txt_java.="	//-->\n";
	$txt_java.="	</SCRIPT> \n";

	
	return ($txt_combosucursales,  $txt_combooperaciones, $txt_comboproveedores, $txt_java);
} 

sub armoComboSucursalesItemsProvee {

	my $object				= shift;								
	my $sucursal_selected	= shift;
	my $item_selected		= shift;
	my $proveedor_selected	= shift;
	my $campo_sucursal		= shift;
	my $campo_item			= shift;
	my $campo_proveedor		= shift;
	my $form				= shift;
	my $id_usuario			= shift;
	my $id_puerto           = shift;
	my $boton_item			= shift;
	my $boton_provee		= shift;
	my $parada				= shift;
	
	#===== SUCURSALES
	
	$Std::Config::debugging_digikol->ShowOnDebug('armoComboSucursalesItemsProvee - Parada : '
										. $parada . '  <br>');  

    my $query = Std::Query->new( $object->{'CONEXION'});

    my $query_stmt  = "";
    $query_stmt   = "SELECT * "; 
    $query_stmt   .= " FROM  isa_sucursales isuc, seg_sucursalesusuarios usuc  "; 
	$query_stmt   .= " WHERE isuc.id_sucursal = usuc.id_sucursal ";
	$query_stmt   .= "   AND usuc.id_usuario = '" . $id_usuario . "' ";
	$query_stmt   .= "   AND isuc.id_sucursal in (1,2,3,7,8) ";
	$query_stmt   .= " ORDER BY isuc.id_sucursal desc ";

	$Std::Config::debugging_digikol->ShowOnDebug('armoComboSucursalesItemsProvee - SUCURSALES : '
										. $query_stmt . '  <br>');  
    $query->querymultiple($query_stmt);
        
    my $filas_sucursales=$query->getfilas();
    my $cantfilas_sucursales=$query->getcantfilas();

	if ($sucursal_selected eq "")
		{$sucursal_selected = $filas_sucursales->[0]{'id_sucursal'};}
		
	my $txt_combosucursales="";
	my $txt_comboitems="";
	my $txt_comboproveedores="";
	my $txt_java="";


	##===== Inicializo Combos
	$txt_combosucursales.="<SELECT name=\"" . $campo_sucursal . "\" 
								onChange=\"redirect(this.options.selectedIndex)\">\n";
	$txt_comboitems			.="\n<SELECT name=\"" . $campo_item . "\">\n";
	$txt_comboproveedores	.="\n<SELECT name=\"" . $campo_proveedor . "\">\n";;

	$txt_java.="<SCRIPT>\n";
	$txt_java.="	<!--\n";
	$txt_java.="	var groups=document." . $form . "." . $campo_sucursal . ".options.length\n";
	### Defino un grupo para los items.
	$txt_java.="	var group=new Array(groups)\n";
	$txt_java.="	for (i=0; i<groups; i++)\n";
	$txt_java.="	group[i]=new Array()\n";
	### Defino un grupo para los proveedores.
	$txt_java.="	var groupProvee=new Array(groups)\n";
	$txt_java.="	for (i=0; i<groups; i++)\n";
	$txt_java.="	groupProvee[i]=new Array()\n";
			        			
    for (my $indice_sucursal=0; $indice_sucursal<$cantfilas_sucursales; $indice_sucursal++) {
   			
   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
   				{
   					$txt_combosucursales.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\" selected>
												" . $filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";
					## Para combo items
					if (!$item_selected)
		   			 	{$txt_comboitems.="<option value=\"0\" selected> </option>\n";}
		  			else
		       			{$txt_comboitems.="<option value=\"0\"> </option>\n";}
						
					## Para combo proveedores	
					if (!$proveedor_selected)
		   			 	{$txt_comboproveedores.="<option value=\"0\" selected> </option>\n";}
		  			else
		       			{$txt_comboproveedores.="<option value=\"0\"> </option>\n";}	
   				}
   			else
	   			{$txt_combosucursales.="<option value=\"" 	. $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\">" 
															. $filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";}

		    my $query = Std::Query->new( $object->{'CONEXION'});
		
			my $base 	= $filas_sucursales->[$indice_sucursal]{'nombre_db'};
			my $schema 	= $filas_sucursales->[$indice_sucursal]{'schema_db'};
		    
			# Grupo Articulos
			my $query_stmt  = "";
		    $query_stmt.="SELECT ";
			$query_stmt.="  isa_items.id_item				 	as id_item, ";
			$query_stmt.="  isa_items.descripcion			 	as desc_item ";
			$query_stmt.=" FROM isa_items ";
			$query_stmt.=" WHERE isa_items.id_estado		= 'OK' ";
			$query_stmt.=" AND	  isa_items.id_sucursal		= '" .  
							$filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "' ";
			if ($parada eq "0")
			{	
				$query_stmt.="  AND ( id_tipo = 'OP' OR id_tipo = 'IN') ";
			}   # Sólo ítems que se calculan para la operación completa
			else
			{
				$query_stmt.="  AND id_tipo			= 'PU' ";
			}			    # Sólo ítems que se calculan por puerto

			$query_stmt.="  ORDER BY orden_impresion, desc_item ";
		
			$Std::Config::debugging_digikol->ShowOnDebug('QUERY ITEMS: ' . $query_stmt . '  <br>');  
		    $query->querymultiple($query_stmt);
		        
		    my $filas_items=$query->getfilas();
		    my $cantfilas_items=$query->getcantfilas();

		 	$txt_java.="group[$indice_sucursal][0]=new Option(\" \",\"0\")\n";
							
		    for (my $indice_items=0; $indice_items<$cantfilas_items; $indice_items++) {
			
	   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
    	    		{
    	    		 ###$Std::Config::debugging_digikol->ShowOnDebug('Query Items: ' . $filas_items->[$indice_items]{'id_item'} . " eq " . $item_selected  . "<br>");
    	    			
					 if ($filas_items->[$indice_items]{'id_item'} eq $item_selected)
        			 	{$txt_comboitems.="<option value=\"" . 
									$filas_items->[$indice_items]{'id_item'} . "\" selected>" . $filas_items->[$indice_items]{'desc_item'} . "</option>\n";}
        			 else
	        			{$txt_comboitems.="<option value=\"" . 
									$filas_items->[$indice_items]{'id_item'} . "\">". $filas_items->[$indice_items]{'desc_item'} . "</option>\n";}
    	    		}
    	    		        		        		
			 	$txt_java.="group[$indice_sucursal][$indice_items+1]=new Option(\"" . 
									$filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "-" . 
									$filas_items->[$indice_items]{'desc_item'} . "\",\"" . $filas_items->[$indice_items]{'id_item'} . "\")\n";
		    }
			# Grupo Proveedores

			my $query_provee="";
			# Se agrega distinct ya que la tabla
			# de prestaciones es por articulos y listo solo proveedores
			$query_provee.=" SELECT distinct isa_prestaciones.id_proveedor, ";
			$query_provee.=" " . $Tango::Config::campo_id_proveedor . " as codigo_proveedor, ";
			$query_provee.=" " . $Tango::Config::campo_desc_proveedor . " as nombre_proveedor ";
			$query_provee.=" FROM isa_prestaciones ";
			$query_provee.="    , " . $base . "." . $schema . "." . $Tango::Config::tablaproveedores . " prov " ; 
			$query_provee.=" WHERE isa_prestaciones.id_puerto 	= '" . $id_puerto . "' ";
			$query_provee.="   AND isa_prestaciones.id_proveedor = " . $Tango::Config::campo_id_proveedor;
			$query_provee.="   AND isa_prestaciones.id_sucursal  = " . $filas_sucursales->[$indice_sucursal]{'id_sucursal'};
			$query_provee.="   AND prov.fecha_inha = '1800-01-01 00:00:00.000'" ;
			$query_provee.=" ORDER BY " . $Tango::Config::campo_desc_proveedor;
					
			##$Std::Config::debugging_digikol->ShowOnDebug('QUERY PROVEEDORES: ' . $query_provee . '  <br>');  
		    my $queryProvee = Std::Query->new( $object->{'CONEXION'});
		    $queryProvee->querymultiple($query_provee);
		        
		    my $filas_provee     =$queryProvee->getfilas();
		    my $cantfilas_provee =$queryProvee->getcantfilas();

		 	$txt_java.="groupProvee[$indice_sucursal][0]=new Option(\" \",\"0\")\n";
							
		    for (my $indice_provee=0; $indice_provee<$cantfilas_provee; $indice_provee++) {
			
	   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
    	    		{
    	    		 ##$Std::Config::debugging_digikol->ShowOnDebug('QUERY PROVEEDORES: ' . $filas_provee->[$indice_provee]{'id_proveedor'} . " eq " . $item_selected  . "<br>");
    	    			
					 if ($filas_provee->[$indice_provee]{'id_proveedor'} eq $proveedor_selected)
        			 	{$txt_comboproveedores.="<option value=\"" . 
									$filas_provee->[$indice_provee]{'id_proveedor'} . "\" selected>" . $filas_provee->[$indice_provee]{'nombre_proveedor'} . "</option>\n";}
        			 else
	        			{$txt_comboproveedores.="<option value=\"" . 
									$filas_provee->[$indice_provee]{'id_proveedor'} . "\">". $filas_provee->[$indice_provee]{'nombre_proveedor'} . "</option>\n";}
    	    		}
    	    		        		        		
			 	$txt_java.="groupProvee[$indice_sucursal][$indice_provee+1]=new Option(\"" . 
									$filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "-" . 
									$filas_provee->[$indice_provee]{'nombre_proveedor'} . "\",\"" . $filas_provee->[$indice_provee]{'id_proveedor'} . "\")\n";
		    }
    }

	$txt_combosucursales	.="</SELECT>\n";
	$txt_comboitems			.="</SELECT>\n" . $boton_item->gethtml();
	$txt_comboproveedores	.="</SELECT>\n" . $boton_provee->gethtml();

	$txt_java.="var temp=document." . $form . "." . $campo_item . "\n";
	$txt_java.="var temp_provee=document." . $form . "." . $campo_proveedor . "\n";
	
	$txt_java.="	function redirect(x){\n";
	$txt_java.="		// Articulos \n";
	$txt_java.="		for (m=temp.options.length-1;m>0;m--)\n";
	$txt_java.="			temp.options[m]=null\n";
	$txt_java.="		for (i=0;i<group[x].length;i++){\n";
	$txt_java.="			temp.options[i]=new Option(group[x][i].text,group[x][i].value)\n";
	$txt_java.="		}\n";
	$txt_java.="		temp.options[0].selected=true\n";
	$txt_java.="		// Proveedores \n";
	$txt_java.="		for (m=temp_provee.options.length-1;m>0;m--)\n";
	$txt_java.="			temp_provee.options[m]=null\n";
	$txt_java.="		for (i=0;i<groupProvee[x].length;i++){\n";
	$txt_java.="			temp_provee.options[i]=new Option(groupProvee[x][i].text   \n";
	$txt_java.="			                                 ,groupProvee[x][i].value) \n";
	$txt_java.="		}\n";
	$txt_java.="		temp_provee.options[0].selected=true\n";
	$txt_java.="	}\n";
	$txt_java.="	//-->\n";
	$txt_java.="	</SCRIPT> \n";

	return ($txt_combosucursales, $txt_comboitems,  $txt_comboproveedores, $txt_java);
}
																				
sub armoComboSucursalesItemsProveeXCliente 
{

	my $object				= shift;								
	my $sucursal_selected	= shift;
	my $item_selected		= shift;
	my $proveedor_selected	= shift;
	my $campo_sucursal		= shift;
	my $campo_item			= shift;
	my $campo_proveedor		= shift;
	my $form				= shift;
	my $id_usuario			= shift;
	my $id_puerto           = shift;
	my $boton_item			= shift;
	my $boton_provee		= shift;
	my $parada				= shift;
	my $id_plancuentas		= shift;
	
	#===== SUCURSALES
	
	$Std::Config::debugging_digikol->ShowOnDebug('armoComboSucursalesItemsProvee - Parada : '
										. $parada . '  <br>');  

    my $query = Std::Query->new( $object->{'CONEXION'});

    my $query_stmt  = "";
    $query_stmt   = "SELECT * "; 
    $query_stmt   .= " FROM  isa_sucursales isuc, seg_sucursalesusuarios usuc  "; 
	$query_stmt   .= " WHERE isuc.id_sucursal = usuc.id_sucursal ";
	$query_stmt   .= "   AND usuc.id_usuario = '" . $id_usuario . "' ";
	$query_stmt   .= "   AND isuc.id_sucursal in (1,2,3,7,8,10) ";
	$query_stmt   .= " ORDER BY isuc.id_sucursal desc ";

	$Std::Config::debugging_digikol->ShowOnDebug('armoComboSucursalesItemsProvee - SUCURSALES : '
										. $query_stmt . '  <br>');  
    $query->querymultiple($query_stmt);
        
    my $filas_sucursales=$query->getfilas();
    my $cantfilas_sucursales=$query->getcantfilas();

	if ($sucursal_selected eq "")
		{$sucursal_selected = $filas_sucursales->[0]{'id_sucursal'};}
		
	my $txt_combosucursales="";
	my $txt_comboitems="";
	my $txt_comboproveedores="";
	my $txt_java="";


	##===== Inicializo Combos
	$txt_combosucursales.="<SELECT name=\"" . $campo_sucursal . "\" 
								onChange=\"redirect(this.options.selectedIndex)\">\n";
	$txt_comboitems			.="\n<SELECT name=\"" . $campo_item . "\">\n";
	$txt_comboproveedores	.="\n<SELECT name=\"" . $campo_proveedor . "\">\n";;

	$txt_java.="<SCRIPT>\n";
	$txt_java.="	<!--\n";
	$txt_java.="	var groups=document." . $form . "." . $campo_sucursal . ".options.length\n";
	### Defino un grupo para los items.
	$txt_java.="	var group=new Array(groups)\n";
	$txt_java.="	for (i=0; i<groups; i++)\n";
	$txt_java.="	group[i]=new Array()\n";
	### Defino un grupo para los proveedores.
	$txt_java.="	var groupProvee=new Array(groups)\n";
	$txt_java.="	for (i=0; i<groups; i++)\n";
	$txt_java.="	groupProvee[i]=new Array()\n";
			        			
    for (my $indice_sucursal=0; $indice_sucursal<$cantfilas_sucursales; $indice_sucursal++) {
   			
   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
   				{
   					$txt_combosucursales.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\" selected>
												" . $filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";
					## Para combo items
					if (!$item_selected)
		   			 	{$txt_comboitems.="<option value=\"0\" selected> </option>\n";}
		  			else
		       			{$txt_comboitems.="<option value=\"0\"> </option>\n";}
						
					## Para combo proveedores	
					if (!$proveedor_selected)
		   			 	{$txt_comboproveedores.="<option value=\"0\" selected> </option>\n";}
		  			else
		       			{$txt_comboproveedores.="<option value=\"0\"> </option>\n";}	
   				}
   			else
	   			{$txt_combosucursales.="<option value=\"" 	. $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\">" 
															. $filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";}

		    my $query = Std::Query->new( $object->{'CONEXION'});
		
			my $base 	= $filas_sucursales->[$indice_sucursal]{'nombre_db'};
			my $schema 	= $filas_sucursales->[$indice_sucursal]{'schema_db'};
		    
			# Grupo Articulos
			my $query_stmt  = "";

			if ( ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq '7' or $filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq '8' 
						or $filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq '10')
							and $id_plancuentas )
			{
				
				$query_stmt.= " SELECT  pci.id_item, nombre_item + ' ( ' + ii.descripcion + ' )' as desc_item
								FROM nav_PlanCuentasItems pci, isa_items ii
								WHERE  pci.id_planCuentas = " . $id_plancuentas . "
									AND pci.id_sucursal = " . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "
									AND pci.id_item = ii.id_item
									AND pci.id_sucursal = ii.id_sucursal
									AND ii.id_estado = \'OK\'
								ORDER BY id_depto, order_list ";
								
				$Std::Config::debugging_digikol->ShowOnDebug('armoComboSucursalesItemsProvee - ARTICULOS : ' . $query_stmt );
				
			}else{
			
				$query_stmt.="SELECT ";
				$query_stmt.="  isa_items.id_item				 	as id_item, ";
				$query_stmt.="  isa_items.descripcion			 	as desc_item ";
				$query_stmt.=" FROM isa_items ";
				$query_stmt.=" WHERE isa_items.id_estado		= 'OK' ";
				$query_stmt.=" AND	  isa_items.id_sucursal		= '" .  
								$filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "' ";
				if ($parada eq "0")
				{	
					$query_stmt.="  AND ( id_tipo = 'OP' OR id_tipo = 'IN') ";
				}   # Sólo ítems que se calculan para la operación completa
				else
				{
					$query_stmt.="  AND id_tipo			= 'PU' ";
				}			    # Sólo ítems que se calculan por puerto
	
				$query_stmt.="  ORDER BY desc_item ";
			
			}
			
			$Std::Config::debugging_digikol->ShowOnDebug('QUERY ITEMS: ' . $query_stmt . '  <br>');  
		    $query->querymultiple($query_stmt);
		        
		    my $filas_items=$query->getfilas();
		    my $cantfilas_items=$query->getcantfilas();

		 	$txt_java.="group[$indice_sucursal][0]=new Option(\" \",\"0\")\n";
							
		    for (my $indice_items=0; $indice_items<$cantfilas_items; $indice_items++) {
			
	   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
    	    		{
    	    		 ###$Std::Config::debugging_digikol->ShowOnDebug('Query Items: ' . $filas_items->[$indice_items]{'id_item'} . " eq " . $item_selected  . "<br>");
    	    			
					 if ($filas_items->[$indice_items]{'id_item'} eq $item_selected)
        			 	{$txt_comboitems.="<option value=\"" . 
									$filas_items->[$indice_items]{'id_item'} . "\" selected>" . $filas_items->[$indice_items]{'desc_item'} . "</option>\n";}
        			 else
	        			{$txt_comboitems.="<option value=\"" . 
									$filas_items->[$indice_items]{'id_item'} . "\">". $filas_items->[$indice_items]{'desc_item'} . "</option>\n";}
    	    		}
    	    		        		        		
			 	$txt_java.="group[$indice_sucursal][$indice_items+1]=new Option(\"" . 
									$filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "-" . 
									$filas_items->[$indice_items]{'desc_item'} . "\",\"" . $filas_items->[$indice_items]{'id_item'} . "\")\n";
		    }
			# Grupo Proveedores

			my $query_provee="";
			# Se agrega distinct ya que la tabla
			# de prestaciones es por articulos y listo solo proveedores
			$query_provee.=" SELECT distinct isa_prestaciones.id_proveedor, ";
			$query_provee.=" " . $Tango::Config::campo_id_proveedor . " as codigo_proveedor, ";
			$query_provee.=" " . $Tango::Config::campo_desc_proveedor . " as nombre_proveedor ";
			$query_provee.=" FROM isa_prestaciones ";
			$query_provee.="    , " . $base . "." . $schema . "." . $Tango::Config::tablaproveedores . " prov " ; 
			$query_provee.=" WHERE isa_prestaciones.id_puerto 	= '" . $id_puerto . "' ";
			$query_provee.="   AND isa_prestaciones.id_proveedor = " . $Tango::Config::campo_id_proveedor;
			$query_provee.="   AND isa_prestaciones.id_sucursal  = " . $filas_sucursales->[$indice_sucursal]{'id_sucursal'};
			$query_provee.="   AND prov.fecha_inha = '1800-01-01 00:00:00.000'" ;
			$query_provee.=" ORDER BY " . $Tango::Config::campo_desc_proveedor;
					
			##$Std::Config::debugging_digikol->ShowOnDebug('QUERY PROVEEDORES: ' . $query_provee . '  <br>');  
		    my $queryProvee = Std::Query->new( $object->{'CONEXION'});
		    $queryProvee->querymultiple($query_provee);
		        
		    my $filas_provee     =$queryProvee->getfilas();
		    my $cantfilas_provee =$queryProvee->getcantfilas();

		 	$txt_java.="groupProvee[$indice_sucursal][0]=new Option(\" \",\"0\")\n";
							
		    for (my $indice_provee=0; $indice_provee<$cantfilas_provee; $indice_provee++) {
			
	   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
    	    		{
    	    		 ##$Std::Config::debugging_digikol->ShowOnDebug('QUERY PROVEEDORES: ' . $filas_provee->[$indice_provee]{'id_proveedor'} . " eq " . $item_selected  . "<br>");
    	    			
					 if ($filas_provee->[$indice_provee]{'id_proveedor'} eq $proveedor_selected)
        			 	{$txt_comboproveedores.="<option value=\"" . 
									$filas_provee->[$indice_provee]{'id_proveedor'} . "\" selected>" . $filas_provee->[$indice_provee]{'nombre_proveedor'} . "</option>\n";}
        			 else
	        			{$txt_comboproveedores.="<option value=\"" . 
									$filas_provee->[$indice_provee]{'id_proveedor'} . "\">". $filas_provee->[$indice_provee]{'nombre_proveedor'} . "</option>\n";}
    	    		}
    	    		        		        		
			 	$txt_java.="groupProvee[$indice_sucursal][$indice_provee+1]=new Option(\"" . 
									$filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "-" . 
									$filas_provee->[$indice_provee]{'nombre_proveedor'} . "\",\"" . $filas_provee->[$indice_provee]{'id_proveedor'} . "\")\n";
		    }
    }

	$txt_combosucursales	.="</SELECT>\n";
	$txt_comboitems			.="</SELECT>\n" . $boton_item->gethtml();
	$txt_comboproveedores	.="</SELECT>\n" . $boton_provee->gethtml();

	$txt_java.="var temp=document." . $form . "." . $campo_item . "\n";
	$txt_java.="var temp_provee=document." . $form . "." . $campo_proveedor . "\n";
	
	$txt_java.="	function redirect(x){\n";
	$txt_java.="		// Articulos \n";
	$txt_java.="		for (m=temp.options.length-1;m>0;m--)\n";
	$txt_java.="			temp.options[m]=null\n";
	$txt_java.="		for (i=0;i<group[x].length;i++){\n";
	$txt_java.="			temp.options[i]=new Option(group[x][i].text,group[x][i].value)\n";
	$txt_java.="		}\n";
	$txt_java.="		temp.options[0].selected=true\n";
	$txt_java.="		// Proveedores \n";
	$txt_java.="		for (m=temp_provee.options.length-1;m>0;m--)\n";
	$txt_java.="			temp_provee.options[m]=null\n";
	$txt_java.="		for (i=0;i<groupProvee[x].length;i++){\n";
	$txt_java.="			temp_provee.options[i]=new Option(groupProvee[x][i].text   \n";
	$txt_java.="			                                 ,groupProvee[x][i].value) \n";
	$txt_java.="		}\n";
	$txt_java.="		temp_provee.options[0].selected=true\n";
	$txt_java.="	}\n";
	$txt_java.="	//-->\n";
	$txt_java.="	</SCRIPT> \n";

	return ($txt_combosucursales, $txt_comboitems,  $txt_comboproveedores, $txt_java);
}

sub armoComboSucursalesProveeItems {

	my $object				= shift;								
	my $sucursal_selected	= shift;
	my $proveedor_selected	= shift;
	my $item_selected		= shift;
	my $campo_sucursal		= shift;
	my $campo_proveedor		= shift;
	my $campo_item			= shift;
	my $form				= shift;
	my $id_usuario			= shift;
		
	
	#===== SUCURSALES
	
	$Std::Config::debugging_digikol->ShowOnDebug('armoComboSucursalesProveeItems <br>');  

    my $query = Std::Query->new( $object->{'CONEXION'});

    my $query_stmt  = "";
    $query_stmt   = "SELECT * "; 
    $query_stmt   .= " FROM  isa_sucursales isuc, seg_sucursalesusuarios usuc  "; 
	$query_stmt   .= " WHERE isuc.id_sucursal = usuc.id_sucursal ";
	$query_stmt   .= "   AND usuc.id_usuario = '" . $id_usuario . "' ";
	$query_stmt   .= " ORDER BY nombre_sucursal ";

	$Std::Config::debugging_digikol->ShowOnDebug('armoComboSucursalesProveeItems - SUCURSALES : '
										. $query_stmt . '  <br>');  
    $query->querymultiple($query_stmt);
        
    my $filas_sucursales=$query->getfilas();
    my $cantfilas_sucursales=$query->getcantfilas();

	if ($sucursal_selected eq "")
		{$sucursal_selected = $filas_sucursales->[0]{'id_sucursal'};}
		
	my $txt_combosucursales="";
	my $txt_comboproveedores="";
	my $txt_comboitems="";
	my $txt_java="";


	##===== Inicializo Combos
	$txt_combosucursales.="<SELECT name=\"" . $campo_sucursal . "\" 
								onChange=\"redirect(this.options.selectedIndex)\">\n";
	$txt_comboproveedores	.="\n<SELECT id=\"" . $campo_proveedor . "\" name=\"" . $campo_proveedor . "\">\n";;
	$txt_comboitems			.="\n<SELECT id=\"" . $campo_item . "\" name=\"" . $campo_item . "\">\n";
	

	$txt_java.="<SCRIPT>\n";
	$txt_java.="	<!--\n";
	$txt_java.="	var groups=document." . $form . "." . $campo_sucursal . ".options.length\n";
	$txt_java.="	var groupsprovs=document." . $form . "." . $campo_proveedor . ".options.length\n";
	### Defino un grupo para los proveedores.																							  
	$txt_java.="	var groupProvee=new Array(groups)\n";
	$txt_java.="	for (i=0; i<groups; i++)\n";
	$txt_java.="	groupProvee[i]=new Array()\n";
	### Defino un grupo para los items.
	$txt_java.="	var group=new Array(groupsprovs)\n";
	$txt_java.="	for (i=0; i<groupsprovs; i++)\n";
	$txt_java.="	group[i]=new Array()\n";
			        			
    for (my $indice_sucursal=0; $indice_sucursal<$cantfilas_sucursales; $indice_sucursal++) {
   			
   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
   				{
												   
   					$txt_combosucursales.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\" selected>
												" . $filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";
					## Para combo proveedores	
					if (!$proveedor_selected)
		 
		   			 	{$txt_comboproveedores.="<option value=\"0\" selected> </option>\n";}
		  			else
		       			{$txt_comboproveedores.="<option value=\"0\"> </option>\n";}	
					## Para combo items
					if (!$item_selected)
		   			 	{$txt_comboitems.="<option value=\"0\" selected> </option>\n";}
		  			else
		       			{$txt_comboitems.="<option value=\"0\"> </option>\n";}	
   				}
   			else
													
	   			{$txt_combosucursales.="<option value=\"" 	. $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\">" 
															. $filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";}
	 

		    my $query = Std::Query->new( $object->{'CONEXION'});
		
			my $base 	= $filas_sucursales->[$indice_sucursal]{'nombre_db'};
			my $schema 	= $filas_sucursales->[$indice_sucursal]{'schema_db'};
		    
			# Grupo Proveedores

			my $query_provee="";
			# Se agrega distinct ya que la tabla
			# de prestaciones es por articulos y listo solo proveedores
			$query_provee.=" SELECT distinct isa_prestaciones.id_proveedor, ";
			$query_provee.=" " . $Tango::Config::campo_id_proveedor . " as codigo_proveedor, ";
			$query_provee.=" " . $Tango::Config::campo_desc_proveedor . " as nombre_proveedor ";
													 
			$query_provee.=" FROM isa_prestaciones ";
			$query_provee.="    , " . $base . "." . $schema . "." . $Tango::Config::tablaproveedores; 
			$query_provee.=" WHERE isa_prestaciones.id_proveedor = " . $Tango::Config::campo_id_proveedor;
			$query_provee.="   AND isa_prestaciones.id_sucursal  = " . $filas_sucursales->[$indice_sucursal]{'id_sucursal'};
			$query_provee.=" ORDER BY " . $Tango::Config::campo_desc_proveedor;
					
			$Std::Config::debugging_digikol->ShowOnDebug('QUERY PROVEEDORES: ' . $query_provee . '  <br>');  
		    my $queryProvee = Std::Query->new( $object->{'CONEXION'});
		    $queryProvee->querymultiple($query_provee);
		        
		    my $filas_provee     =$queryProvee->getfilas();
		    my $cantfilas_provee =$queryProvee->getcantfilas();

		 	$txt_java.="groupProvee[$indice_sucursal][0]=new Option(\" \",\"0\")\n";
			
					
		    for (my $indice_provee=0; $indice_provee<$cantfilas_provee; $indice_provee++) 
			{
			
	   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
    	    		{
    	    		 $Std::Config::debugging_digikol->ShowOnDebug('Query Proveedores: ' . 
									$filas_provee->[$indice_provee]{'id_proveedor'} . " eq " . $proveedor_selected  . "<br>");
    	    			
					 if ($filas_provee->[$indice_provee]{'id_proveedor'} eq $proveedor_selected)
        			 	{$txt_comboproveedores.="<option value=\"" . 
									$filas_provee->[$indice_provee]{'id_proveedor'} . "\" selected>" . 
													$filas_provee->[$indice_provee]{'nombre_proveedor'} . "</option>\n";}
        			 else
	        			{$txt_comboproveedores.="<option value=\"" . 
									$filas_provee->[$indice_provee]{'id_proveedor'} . "\">". 
									$filas_provee->[$indice_provee]{'nombre_proveedor'} . "</option>\n";}
    	    		}
    	    		        		        		
			 	$txt_java.="groupProvee[$indice_sucursal][$indice_provee+1]=new Option(\"" . 
									$filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "-" . 
									$filas_provee->[$indice_provee]{'nombre_proveedor'} . "\",\"" . 
												$filas_provee->[$indice_provee]{'id_proveedor'} . "\")\n";
												
				# Grupo Articulos
				my $query_stmt  = "";
				$query_stmt.=" SELECT DISTINCT p.id_item, ";
				$query_stmt.=" i.descripcion ";
								   
				$query_stmt.=" FROM isa_prestaciones p";
				$query_stmt.="    , isa_items i"; 
				$query_stmt.=" WHERE p.id_proveedor = " . $filas_provee->[$indice_provee]{'id_proveedor'};
				$query_stmt.="   AND p.id_sucursal  = " . $filas_sucursales->[$indice_sucursal]{'id_sucursal'};
				$query_stmt.="   AND p.id_item 					 = i.id_item ";
				$query_stmt.="   AND p.id_sucursal 				 = i.id_sucursal";
				$query_stmt.=" ORDER BY i.descripcion ";
		
				$Std::Config::debugging_digikol->ShowOnDebug('QUERY ITEMS: ' . $query_stmt . '  <br>');  
				$query->querymultiple($query_stmt);
				
				
				my $filas_items=$query->getfilas();
				my $cantfilas_items=$query->getcantfilas();

				$txt_java.="group[$indice_sucursal][0]=new Option(\" \",\"0\")\n";
								
				for (my $indice_items=0; $indice_items<$cantfilas_items; $indice_items++) {
				
					if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
						{
						 $Std::Config::debugging_digikol->ShowOnDebug('QUERY ITEMS: ' . 
											$filas_items->[$indice_items]{'id_item'} . " eq " . $item_selected  . "<br>");
							
						 if ($filas_items->[$indice_items]{'id_item'} eq $proveedor_selected)
							{$txt_comboitems.="<option value=\"" . 
										$filas_items->[$indice_items]{'id_item'} . "\" selected>" .
													$filas_items->[$indice_items]{'descripcion'} . "</option>\n";}
						 else
							{$txt_comboitems.="<option value=\"" . 
										$filas_items->[$indice_items]{'id_item'} . "\">". 
												$filas_items->[$indice_items]{'descripcion'} . "</option>\n";}
						}
														
					$txt_java.="group[$indice_sucursal][$indice_provee+1]=new Option(\"" . 
										$filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "-" . 
										$filas_items->[$indice_items]{'descripcion'} . "\",\"" .
										$filas_items->[$indice_items]{'id_item'} . "\")\n";
				}								
		    }
			
			
			
    }

	$txt_combosucursales	.="</SELECT>\n";
	$txt_comboitems			.="</SELECT>\n" ;
	$txt_comboproveedores	.="</SELECT>\n" ;

	$txt_java.="var temp=document." . $form . "." . $campo_item . "\n";
	$txt_java.="var temp_provee=document." . $form . "." . $campo_proveedor . "\n";
	
	$txt_java.="	function redirect(x){\n";
	$txt_java.="		// Articulos \n";
	$txt_java.="		for (m=temp.options.length-1;m>0;m--)\n";
	$txt_java.="			temp.options[m]=null\n";
	$txt_java.="		for (i=0;i<group[x].length;i++){\n";
	$txt_java.="			temp.options[i]=new Option(group[x][i].text,group[x][i].value)\n";
	$txt_java.="		}\n";
	$txt_java.="		temp.options[0].selected=true\n";
 
				   
																		   
												
	$txt_java.="		// Proveedores \n";
	$txt_java.="		for (m=temp_provee.options.length-1;m>0;m--)\n";
	$txt_java.="			temp_provee.options[m]=null\n";
	$txt_java.="		for (i=0;i<groupProvee[x].length;i++){\n";
	$txt_java.="			temp_provee.options[i]=new Option(groupProvee[x][i].text   \n";
	$txt_java.="			                                 ,groupProvee[x][i].value) \n";
	$txt_java.="		}\n";
	$txt_java.="		temp_provee.options[0].selected=true\n";
	$txt_java.="	}\n";
	$txt_java.="	//-->\n";
	$txt_java.="	</SCRIPT> \n";

	return ($txt_combosucursales,  $txt_comboproveedores, $txt_comboitems,$txt_java);
}

sub armoComboSucursalesPropuestasActivas {

	my $object				= shift;
	my $sucursal_selected	= shift;
	my $propuesta_selected	= shift;
	my $campo_sucursal		= shift;
	my $campo_propuesta		= shift;
	my $form				= shift;
	my $id_usuario			= shift; 
	
	#===== Sucursales

    my $query = Std::Query->new( $object->{'CONEXION'});

    my $query_stmt  = "";
    $query_stmt   = "SELECT isuc.* "; 
    $query_stmt   .= " FROM  isa_sucursales isuc, seg_sucursalesusuarios usuc  "; 
	$query_stmt   .= " WHERE isuc.id_sucursal = usuc.id_sucursal ";
	$query_stmt   .= "   AND usuc.id_usuario = '" . $id_usuario . "' ";
	$query_stmt   .= " ORDER BY nombre_sucursal ";

	$Std::Config::debugging_digikol->ShowOnDebug('SUCURSAL PM armoComboSucursalesPropuestasActivas ID SUCURSAL : ' . $sucursal_selected .  "<br>");
	$Std::Config::debugging_digikol->ShowOnDebug('SUCURSAL PM armoComboSucursalesPropuestasActivas ID PROPUESTA : ' . $propuesta_selected .  "<br>");
    $query->querymultiple($query_stmt);
        
    my $filas_sucursales	=$query->getfilas();
    my $cantfilas_sucursales=$query->getcantfilas();

	if ($sucursal_selected eq "")
		{$sucursal_selected = $filas_sucursales->[0]{'id_sucursal'};}
		
		
	my $propuestaaux = "";	
	if ( $propuesta_selected)
	{
		$propuestaaux = Pag::Propuesta->new($object->{'CONEXION'}, 1, $propuesta_selected);
		
	}
	
			
	my $txt_combosucursal="";
	my $txt_java="";
	my $txt_combopropuesta="";


	##===== Inicializo Combos
	$txt_combosucursal.="<SELECT name=\"" . $campo_sucursal . "\" onChange=\"redirectPropuestas(this.options.selectedIndex)\">\n";
	$txt_combopropuesta.="<SELECT name=\"" . $campo_propuesta . "\">\n";

	##===== Inicializo Script

	$txt_java.="<SCRIPT>\n";
	$txt_java.="	<!--\n";
	$txt_java.="	var groupsPropuesta=document." .  $form . "." . $campo_sucursal . ".options.length\n";
	$txt_java.="	var grouPropuesta=new Array(groupsPropuesta)\n";
	$txt_java.="	for (i=0; i<groupsPropuesta; i++)\n";
	$txt_java.="	groupPropuesta[i]=new Array()\n";
			        			
    for (my $indice_sucursal=0; $indice_sucursal<$cantfilas_sucursales; $indice_sucursal++) 
	{
   			
   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
   				{
   					$txt_combosucursal.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\" selected>" . 
											$filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";
		
					if (!$propuesta_selected)
		   			 	{$txt_combopropuesta.="<option value=\"0\" selected>Propuesta no definida</option>\n";}
		  			else
		       			{
						 $txt_combopropuesta.="<option value=\"" . $propuestaaux->getProperty('id_propuesta'). "\" selected>" . 
								 $propuestaaux->getProperty('fecha_pago_estimada') . ' - ' . $propuestaaux->getProperty('estado') . "</option>\n";
						}					
						
   				}
   			else
	   			{$txt_combosucursal.="<option value=\"" . $filas_sucursales->[$indice_sucursal]{'id_sucursal'} . "\">" . 
														$filas_sucursales->[$indice_sucursal]{'nombre_sucursal'} . "</option>\n";}

		    my $query = Std::Query->new( $object->{'CONEXION'});
			
					
		    my $query_stmt  = "";
		    $query_stmt   = "SELECT id_propuesta,  CAST(fecha_pago_estimada AS VARCHAR) + ' - ' + estado desc_propuesta"; 
		    $query_stmt   .= " FROM  isa_propuesta_pagos_cab "; 
		    $query_stmt   .= " WHERE estado = 'BORRADOR' "; 
		    $query_stmt   .= " ORDER BY fecha_pago_estimada desc ";
			
			 $Std::Config::debugging_digikol->ShowOnDebug('Query propuestas: ' . $query_stmt	  . "<br>");
		
		    $query->querymultiple($query_stmt);
		        
		    my $filas_propuestas=$query->getfilas();
		    my $cantfilas_propuestas=$query->getcantfilas();
			$Std::Config::debugging_digikol->ShowOnDebug('Cant_propuestas -> ' . $cantfilas_propuestas . "<br> ");       

		 	$txt_java.="groupPropuesta[" . $indice_sucursal . "][0]=new Option(\"Sin Propuesta \",\"0\")\n";
			
		
		    for (my $indice_propuesta=0; $indice_propuesta<$cantfilas_propuestas; $indice_propuesta++) 
			{
				      

	   			if ($filas_sucursales->[$indice_sucursal]{'id_sucursal'} eq $sucursal_selected)
    	    		{
    	    		    	    			
					 if ($filas_propuestas->[$indice_propuesta]{'id_propuesta'} eq $propuesta_selected)
        			 	{$txt_combopropuesta.="<option value=\"" . 
									$filas_propuestas->[$indice_propuesta]{'id_propuesta'} . \" selected>" . 
									$filas_propuestas->[$indice_propuesta]{'desc_propuesta'} . "</option>\n";}
        			 else 
	        			{
							$txt_combopropuesta.="<option value=\"" . 
									$filas_propuestas->[$indice_propuesta]{'id_propuesta'} . "\"> " . 
									$filas_propuestas->[$indice_propuesta]{'desc_propuesta'} . "</option>\n";
						}
    	    		}
					
					$txt_java.="groupPropuesta[$indice_sucursal][$indice_propuesta+1]=
								new Option(\"$filas_propuestas->[$indice_propuesta]{'desc_propuesta'}\",\"$filas_propuestas->[$indice_propuesta]{'id_propuesta'}\")\n";
					
    	    		       		        		
		    }
    }

	$txt_combosucursal.="</SELECT>\n";
	$txt_combopropuesta.="</SELECT>\n";

	$txt_java.="var temp=document." .  $form . ".id_propuesta\n";
	
	$txt_java.="	function redirectPropuesta(x){\n";
	$txt_java.="	for (m=temp.options.length-1;m>0;m--)\n";
	$txt_java.="	temp.options[m]=null\n";
	$txt_java.="	for (i=0;i<groupPropuesta[x].length;i++){\n";
	$txt_java.="	temp.options[i]=new Option(groupPropuesta[x][i].text,groupPropuesta[x][i].value)\n";
	$txt_java.="	}\n";
	$txt_java.="	temp.options[0].selected=true\n";
	$txt_java.="	}\n";
	$txt_java.="	//-->\n";
	$txt_java.="	</SCRIPT> \n";

	return ($txt_combosucursal, $txt_combopropuesta,  $txt_java);
}

sub getSucursalFromEmpresa ()
{
	my $object			= shift;
	my $empresa_input	= shift;


	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $queryst="";
	$queryst.=" SELECT e.id_sucursal ";
	$queryst.=" FROM  cmp_empresas e";
	$queryst.=" WHERE 1 = 1 "; 
	$queryst.="   AND e.id_empresa = " . $empresa_input ;
	
	$Std::Config::debugging_digikol->ShowOnDebug('Sucursal.pm : getSucursalFromEmpresa---> ' 
								. $queryst . ' <br>');
	my $query_rec = $query->queryrecord($queryst);

	return $query_rec->{'id_sucursal'};

}

##Combo sucursales
sub armoComboSucursales{

	my $object			= shift;
	my $id_usuario		= shift;
	my $sucursales		= shift;
	my $nombre_combo	= shift;
	my $blank			= shift;			 
	
	my $where;
	
	if ($sucursales){
		$where = " and isuc.id_sucursal in ".$sucursales." ";
	}
	
    my $query_stmt  = "";
    $query_stmt   = "SELECT * "; 
    $query_stmt   .= " FROM  isa_sucursales isuc, seg_sucursalesusuarios usuc  "; 
	$query_stmt   .= " WHERE isuc.id_sucursal = usuc.id_sucursal ".$where." ";
	$query_stmt   .= "   AND usuc.id_usuario = '" . $id_usuario . "' ";
	$query_stmt   .= " ORDER BY isuc.id_sucursal ";

	$Std::Config::debugging_digikol->ShowOnDebug('Combo sucursales  -> ' . $query_stmt . "<br> ");            
	my $query	= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($query_stmt);
	
	my $arreglo	= $query->getfilas();
	my $cant   	= $query->getcantfilas();
	
	if (!$nombre_combo){
		$nombre_combo = 'id_sucursal';
	}
	
	my $combotipo= Std::ComboOpciones->new($nombre_combo, '');
	
	if ($blank){
		$combotipo->addopcion('','');
	}
	
    for (my $x=0; $x<$cant; $x++)
	{
		$combotipo->addopcion($arreglo->[$x]{'id_sucursal'},$arreglo->[$x]{'nombre_sucursal'});
	}
  
	return $combotipo;
}

##Combo sucursales
sub armoComboClientesTodos{

	my $object			= shift;
	my $id_usuario		= shift;
	my $nombre_combo	= shift;
	my $blank			= shift;

    my $query_stmt  = "";
    $query_stmt   = "
					SELECT RAZON_SOCI+COD_CLIENT COLLATE Modern_Spanish_CI_AI as cod_client, REPLACE((RAZON_SOCI + ' (' + COD_CLIENT COLLATE Modern_Spanish_CI_AI + 		
									')'), CHAR(13)+CHAR(10), '') as desc_cliente 

					FROM  isa_2005_solo_informes.dbo.gva14 
					
					UNION 
					
					SELECT RAZON_SOCI+COD_CLIENT COLLATE Modern_Spanish_CI_AI as cod_client, REPLACE((RAZON_SOCI + ' (' + COD_CLIENT COLLATE Modern_Spanish_CI_AI + 		
														')'), CHAR(13)+CHAR(10), '') as desc_cliente 
					
					FROM  isa_UK.dbo.gva14
					
					UNION 
					
					SELECT RAZON_SOCI+COD_CLIENT COLLATE Modern_Spanish_CI_AI as cod_client, REPLACE((RAZON_SOCI + ' (' + COD_CLIENT COLLATE Modern_Spanish_CI_AI + 		
														')'), CHAR(13)+CHAR(10), '') as desc_cliente 
					
					FROM  isa_UY.dbo.gva14
					
					UNION 
					
					SELECT RAZON_SOCI+COD_CLIENT COLLATE Modern_Spanish_CI_AI as cod_client, REPLACE((RAZON_SOCI + ' (' + COD_CLIENT COLLATE Modern_Spanish_CI_AI + 		
														')'), CHAR(13)+CHAR(10), '') as desc_cliente
					
					FROM  isa_CH.dbo.gva14
					
					UNION 
					
					SELECT RAZON_SOCI+COD_CLIENT COLLATE Modern_Spanish_CI_AI as cod_client, REPLACE((RAZON_SOCI + ' (' + COD_CLIENT COLLATE Modern_Spanish_CI_AI + 		
														')'), CHAR(13)+CHAR(10), '') as desc_cliente 
					
					FROM  INDEP_UY.dbo.gva14
					
					UNION 
					
					SELECT RAZON_SOCI+COD_CLIENT COLLATE Modern_Spanish_CI_AI as cod_client, REPLACE((RAZON_SOCI + ' (' + COD_CLIENT COLLATE Modern_Spanish_CI_AI + 		
														')'), CHAR(13)+CHAR(10), '') as desc_cliente 
					
					FROM  Tsolis.dbo.gva14
					
					UNION 
					
					SELECT RAZON_SOCI+COD_CLIENT COLLATE Modern_Spanish_CI_AI as cod_client, REPLACE((RAZON_SOCI + ' (' + COD_CLIENT COLLATE Modern_Spanish_CI_AI + 		
														')'), CHAR(13)+CHAR(10), '') as desc_cliente 
					
					FROM  Tsolis_URU.dbo.gva14
 
					UNION 
					
					SELECT RAZON_SOCI+COD_CLIENT COLLATE Modern_Spanish_CI_AI as cod_client, REPLACE((RAZON_SOCI + ' (' + COD_CLIENT COLLATE Modern_Spanish_CI_AI + 		
														')'), CHAR(13)+CHAR(10), '') as desc_cliente 
					
					FROM  Cruising_Ush.dbo.gva14

					order by desc_cliente  ";

	$Std::Config::debugging_digikol->ShowOnDebug('Combo sucursales  -> ' . $query_stmt . "<br> ");            
	my $query	= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($query_stmt);
	
	my $arreglo	= $query->getfilas();
	my $cant   	= $query->getcantfilas();
	
	if (!$nombre_combo){
		$nombre_combo = 'cliente';
	}
	
	my $combotipo= Std::ComboOpciones->new($nombre_combo, '','',1);
	
	if ($blank){
		$combotipo->addopcion('','');
	}
	
    for (my $x=0; $x<$cant; $x++)
	{
		$combotipo->addopcion($arreglo->[$x]{'cod_client'},$arreglo->[$x]{'desc_cliente'});
	}
  
	return $combotipo;
}


##Combo sucursales
sub armoComboClientesTodos2{

	my $object			= shift;
	my $id_usuario		= shift;
	my $nombre_combo	= shift;
	my $blank			= shift;

    my $query_stmt  = "";
    $query_stmt   = "
					SELECT  RAZON_SOCI+COD_CLIENT COLLATE Modern_Spanish_CI_AI as cod_client, REPLACE((RAZON_SOCI + ' (' + COD_CLIENT COLLATE Modern_Spanish_CI_AI + 		
									')'), CHAR(13)+CHAR(10), '') as desc_cliente 

					FROM  isa_2005_solo_informes.dbo.gva14 
					
					where cod_client not in ('123911','103846')
				
 UNION 
					
					SELECT RAZON_SOCI+COD_CLIENT COLLATE Modern_Spanish_CI_AI as cod_client, REPLACE((RAZON_SOCI + ' (' + COD_CLIENT COLLATE Modern_Spanish_CI_AI + 		
														')'), CHAR(13)+CHAR(10), '') as desc_cliente 
					
					FROM  isa_UK.dbo.gva14
					
					UNION 
					
					SELECT RAZON_SOCI+COD_CLIENT COLLATE Modern_Spanish_CI_AI as cod_client, REPLACE((RAZON_SOCI + ' (' + COD_CLIENT COLLATE Modern_Spanish_CI_AI + 		
														')'), CHAR(13)+CHAR(10), '') as desc_cliente 
					
					FROM  isa_UY.dbo.gva14
					
					UNION 
					
					SELECT RAZON_SOCI+COD_CLIENT COLLATE Modern_Spanish_CI_AI as cod_client, REPLACE((RAZON_SOCI + ' (' + COD_CLIENT COLLATE Modern_Spanish_CI_AI + 		
														')'), CHAR(13)+CHAR(10), '') as desc_cliente
					
					FROM  isa_CH.dbo.gva14
					
					UNION 
					
					SELECT RAZON_SOCI+COD_CLIENT COLLATE Modern_Spanish_CI_AI as cod_client, REPLACE((RAZON_SOCI + ' (' + COD_CLIENT COLLATE Modern_Spanish_CI_AI + 		
														')'), CHAR(13)+CHAR(10), '') as desc_cliente 
					
					FROM  INDEP_UY.dbo.gva14
					
					UNION 
					
					SELECT RAZON_SOCI+COD_CLIENT COLLATE Modern_Spanish_CI_AI as cod_client, REPLACE((RAZON_SOCI + ' (' + COD_CLIENT COLLATE Modern_Spanish_CI_AI + 		
														')'), CHAR(13)+CHAR(10), '') as desc_cliente 
					
					FROM  Tsolis.dbo.gva14
					
					UNION 
					
					SELECT RAZON_SOCI+COD_CLIENT COLLATE Modern_Spanish_CI_AI as cod_client, REPLACE((RAZON_SOCI + ' (' + COD_CLIENT COLLATE Modern_Spanish_CI_AI + 		
														')'), CHAR(13)+CHAR(10), '') as desc_cliente 
					
					FROM  Tsolis_URU.dbo.gva14

					order by desc_cliente  ";

	$Std::Config::debugging_digikol->ShowOnDebug('Combo sucursales  -> ' . $query_stmt . "<br> ");            
	my $query	= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($query_stmt);
	
	my $arreglo	= $query->getfilas();
	my $cant   	= $query->getcantfilas();
	
	if (!$nombre_combo){
		$nombre_combo = 'cliente';
	}
	
	my $combotipo= Std::ComboOpciones->new($nombre_combo, '','',1);
	
	if ($blank){
		$combotipo->addopcion('','');
	}
	
    for (my $x=0; $x<$cant; $x++)
	{
		$combotipo->addopcion($arreglo->[$x]{'cod_client'},$arreglo->[$x]{'desc_cliente'});
	}
  
	return $combotipo;
}


##Combo sucursales
sub armoComboSucursalesMultiple{

	my $object			= shift;
	my $id_usuario		= shift;
	my $sucursales		= shift;
	my $nombre_combo	= shift;
	my $blank			= shift;			 
	
	my $where;
	
	if ($sucursales){
		$where = " and isuc.id_sucursal in ".$sucursales." ";
	}
	
    my $query_stmt  = "";
    $query_stmt   = "SELECT * "; 
    $query_stmt   .= " FROM  isa_sucursales isuc, seg_sucursalesusuarios usuc  "; 
	$query_stmt   .= " WHERE isuc.id_sucursal = usuc.id_sucursal ".$where." ";
	$query_stmt   .= "   AND usuc.id_usuario = '" . $id_usuario . "' ";
	$query_stmt   .= " ORDER BY isuc.id_sucursal ";

	$Std::Config::debugging_digikol->ShowOnDebug('Combo sucursales  -> ' . $query_stmt . "<br> ");            
	my $query	= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($query_stmt);
	
	my $arreglo	= $query->getfilas();
	my $cant   	= $query->getcantfilas();
	
	if (!$nombre_combo){
		$nombre_combo = 'id_sucursal';
	}
	
	my $combotipo= Std::ComboOpciones->new($nombre_combo, '','',1);
	
	if ($blank){
		$combotipo->addopcion('','');
	}
	
    for (my $x=0; $x<$cant; $x++)
	{
		$combotipo->addopcion($arreglo->[$x]{'id_sucursal'},$arreglo->[$x]{'nombre_sucursal'});
	}
  
	return $combotipo;
}
1;
