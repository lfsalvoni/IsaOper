#!/usr/bin/perl 
##############################################################################
# Nombre Clase: 	Reglas Comerciales
# Ubicación:		Ope
# Descripción: 		Administra Reglas Comerciales
#
# Version:				1.00
# Fecha de Release:		05/04/2017
# Autor:				Martha Quinteros
##############################################################################
package Ope::ReglaComercial;
use strict;

use Ope::Sucursal;
use Ope::Operacion;

sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $id_sucursal		= shift;
	my $id_regla		= shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( $id_regla ne "" && $id_sucursal ne "" ) {
		$object->getDatosCabeceraRegla($id_regla, $id_sucursal);
	}
	else {
		$object->inicializoRegla();
	}

	return $object;
}

sub getDatosCabeceraRegla {
	my $object      	= shift;
	my $id_regla		= shift;
	my $id_sucursal		= shift;

	my $fechaaux	= Std::Fecha->new();
	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $id_sucursal);
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.="   	id_regla, ";
	$queryst.="   	id_sucursal, ";
	$queryst.="   	nombre_regla, ";
	$queryst.=	$fechaaux->getSqlServerSelect('fecha_alta', 'fecha_alta') . ", ";
	$queryst.=" 	usuario_alta, ";
	$queryst.=$fechaaux->getSqlServerSelect('fecha_mod', 'fecha_mod') . ", ";
	$queryst.=$fechaaux->getSqlServerSelect('fecha_cierre', 'fecha_cierre') . ", ";
	$queryst.=" 	usuario_modif,  ";
	$queryst.=" 	observacion,  ";
	$queryst.=" 	motivo_cierre  ";
	$queryst.=" FROM  isa_ac_reglas_cab ";
	$queryst.=" WHERE  id_regla		=" . $id_regla;
	$queryst.="  AND   id_sucursal	=" . $id_sucursal;
	$Std::Config::debugging_digikol->ShowOnDebug('ReglaComercial.pm --> getDatosCabeceraRegla:'	. $queryst	. '... <br>');	
	
	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('id_regla',			$query_rec->{'id_regla'} );
	$object->setProperty('nombre_regla',		$query_rec->{'nombre_regla'} );
	$object->setProperty('fecha_alta', 	  		$query_rec->{'fecha_alta'} );
	$object->setProperty('usuario_alta', 		$query_rec->{'usuario_alta'} );
	$object->setProperty('fecha_mod', 	  		$query_rec->{'fecha_mod'} );
	$object->setProperty('fecha_cierre', 		$query_rec->{'fecha_cierre'} );
	$object->setProperty('id_sucursal', 		$query_rec->{'id_sucursal'} );
	$object->setProperty('usuario_modif', 		$query_rec->{'usuario_modif'}  );
	$object->setProperty('observacion', 		$query_rec->{'observacion'}  );
	$object->setProperty('motivo_cierre_regla', $query_rec->{'motivo_cierre'}  );
	

	return 1;
}

sub GetDetalleRegla() {
	my $object			= shift;
	my $id_puerto		= shift;
	
	
    
	#=== Cargo el Item de Puerto
	my $queryst="";
	$queryst.=" SELECT  ";
	$queryst.=" 	rd.id_regla, ";
	$queryst.=" 	rc.nombre_regla, ";
	$queryst.=" 	rd.id_puerto, ";
	$queryst.=" 	ipu.descripcion as nombre_puerto, ";
	$queryst.=" 	rd.id_sucursal, ";
	$queryst.=" 	rd.id_linea, ";
	$queryst.=" 	isuc.nombre_sucursal, ";
	$queryst.=" 	rd.id_item, ";
	$queryst.=" 	rd.tipo_serv, ";
	$queryst.=" 	its.descrip_tipo_serv, ";
	$queryst.=" 	rd.formula_calculo, ";
	##$queryst.=" 	rd.formula, ";
	$queryst.=" 	rd.valor1, ";
	$queryst.=" 	rd.valor2, ";
	$queryst.=" 	rd.observacion ";
	$queryst.=" FROM isa_ac_reglas_det rd, isa_ac_reglas_cab rc, isa_tipo_servicios its, isa_sucursales isuc, isa_puertos ipu ";
	$queryst.=" WHERE rd.id_regla 			= " . $object->getProperty('id_regla');
	$queryst.="  AND  rd.id_puerto			= '".$id_puerto."' ";
	$queryst.="  AND  tipo_serv			= its.id_tipo_serv ";
	$queryst.="  AND  rd.id_sucursal	= isuc.id_sucursal ";
	$queryst.="  AND  rd.id_puerto		= ipu.id_puerto ";
	$queryst.="  AND  rd.id_regla		= rc.id_regla ";
	$queryst.="  ORDER BY rd.id_item , ipu.descripcion  ";
	$Std::Config::debugging_digikol->ShowOnDebug('ReglaComercial.pm --> GetDetalleRegla:  ' . $queryst . '<br>'); 
	my $query		= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);
	my $arregloitems	= $query->getfilas();
	my $cantitems   	= $query->getcantfilas();


	return $arregloitems, $cantitems;
}


sub GetPuertosRegla() {
	my $object			= shift;
	
	
    
	#=== Cargo el Item de Puerto
	my $queryst="";
	$queryst.=" SELECT distinct ";
	$queryst.=" 	p.id_puerto, ";
	$queryst.=" 	p.descripcion ";
	$queryst.=" FROM isa_ac_reglas_det r";
	$queryst.=" JOIN isa_puertos p on r.id_puerto = p.id_puerto ";
	$queryst.=" WHERE r.id_regla 		= " . $object->getProperty('id_regla');
	$queryst.="  ORDER BY p.descripcion  ";
	$Std::Config::debugging_digikol->ShowOnDebug('ReglaComercial.pm --> GetPuertosRegla:  ' . $queryst . '<br>'); 
	my $query		= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);
	my $arregloitems	= $query->getfilas();
	my $cantitems   	= $query->getcantfilas();


	return $arregloitems, $cantitems;
}

sub ArmoTablaPuertosRegla () {
	my $object			= shift;
	my $id_item 		= shift;
	my $forminput 		= shift;
	my $tipo_serv 		= shift;
	my $formula_calculo	= shift;

	my $txt_errores	= shift;

	my $arreglopuertos;
	my $cantpuertos = 0;

	#=== Cargo el Array de Puertos
	my $querypuertos= Std::Query->new($object->{'CONEXION'});
	$querypuertos->querymultiple("SELECT * FROM isa_puertos WHERE id_estado = 'OK' AND bonificable = 1 ORDER BY descripcion");
	$arreglopuertos	= $querypuertos->getfilas();
	$cantpuertos   	= $querypuertos->getcantfilas(); 
	 

    my $listado_html	="";
    my $validaciones	="";
    $listado_html .= "<table border=0 cellpadding=2 cellspacing=0>\n";
	
	
	#==== Header de la Columna Puerto
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_puerto');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Puerto');
	my $atributos=undef;
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Precio
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_valor');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Valor');
	my $atributos=undef;
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Valor1
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_observaciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Observaciones');
	my $atributos=undef;
	$atributos->{'width'}='100';
	$atributos->{'style'}='text-align:center';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Campo cantidad de registros
	my $tag2 = Std::HTMLObject->new();	
	$tag2->setproperty('tipo','hidden');
	$tag2->setproperty('name','cant_puertos');
	$tag2->setproperty('value',$cantpuertos);
	my $atributos=undef;
	$tag2->setproperty('atributos',$atributos);
	$listado_html.=$tag2->gethtml();


	
    for (my $x_puertos=0; $x_puertos<$cantpuertos; $x_puertos++)
	 {
	 	my $id_puerto	= $arreglopuertos->[$x_puertos]{'id_puerto'};
	 	my $desc_puerto	= $arreglopuertos->[$x_puertos]{'descripcion'};

		$listado_html .= "<tr>\n";
		#==== Detalle de la Columna Puerto
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','puerto_' . $x_puertos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content',$desc_puerto);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
		my $precio= 0.00;
		my $observaciones;
		if ($object->getProperty('id_regla')){
			($precio, $observaciones) = $object->getValorRegla($id_item, $id_puerto, $tipo_serv, $formula_calculo);
		}
		
		if ($forminput){
			if ($forminput->getfield('precio_unitario_'.$x_puertos)){
				$precio = $forminput->getfield('precio_unitario_'.$x_puertos);
				$observaciones = $forminput->getfield('observaciones_'.$x_puertos);
			}
		}
		
		my $campoaux = Std::HTMLObject->new();
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name', 'precio_unitario_'.$x_puertos);
		$campoaux->setproperty('value',$precio);
		my $atributos=undef;
		$atributos->{'size'}='5';
		$atributos->{'maxlength'}='10';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('validacion','decimal');
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		my $content= $campoaux->gethtml();
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','precio'.$x_puertos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','id_puerto_' . $x_puertos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('value',$id_puerto);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
		my $campoaux = Std::HTMLObject->new();
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name', 'observaciones_'.$x_puertos);
		$campoaux->setproperty('value',$observaciones);
		my $atributos=undef;
		$atributos->{'size'}='30';
		$atributos->{'maxlength'}='360';
		$campoaux->setproperty('atributos',$atributos);
		$campoaux->setproperty('nulos','S');
		$validaciones.= $campoaux->getvalidacionsubmit();
		my $content= $campoaux->gethtml();
		
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','observ'.$x_puertos);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		$listado_html .= "</tr>\n";
	 }

   $listado_html .= "<tr>\n";

   $listado_html .= "</table>\n";

   return $listado_html, $validaciones;
}

sub GetDatosLinea() {
	my $object			= shift;
	my $id_linea		= shift;
	
    
	#=== Cargo el Item de Puerto
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" 	rd.id_regla, ";
	$queryst.=" 	rc.nombre_regla, ";
	$queryst.=" 	rd.id_puerto, ";
	$queryst.=" 	ipu.descripcion as nombre_puerto, ";
	$queryst.=" 	rd.id_sucursal, ";
	$queryst.=" 	rd.id_linea, ";
	$queryst.=" 	isuc.nombre_sucursal, ";
	$queryst.=" 	rd.id_item, ";
	$queryst.=" 	rd.tipo_serv, ";
	$queryst.=" 	ii.descripcion as item, ";
	$queryst.=" 	its.descrip_tipo_serv, ";
	$queryst.=" 	rd.formula_calculo, ";
	##$queryst.=" 	rd.formula, ";
	$queryst.=" 	rd.valor1, ";
	$queryst.=" 	rd.valor2, ";
	$queryst.=" 	rd.observacion ";
	$queryst.=" FROM isa_ac_reglas_det rd, isa_ac_reglas_cab rc, isa_tipo_servicios its, isa_sucursales isuc, isa_puertos ipu, isa_items ii ";
	$queryst.=" WHERE rd.id_regla 			= " . $object->getProperty('id_regla');
	$queryst.="  AND  tipo_serv			= its.id_tipo_serv ";
	$queryst.="  AND  rd.id_sucursal	= isuc.id_sucursal ";
	$queryst.="  AND  rd.id_puerto		= ipu.id_puerto ";
	$queryst.="  AND  rd.id_regla		= rc.id_regla ";
	$queryst.="  AND  rd.id_item		= ii.id_item ";
	$queryst.="  AND  rd.id_sucursal	= ii.id_sucursal ";
	if ( $id_linea) 
	{
		$queryst.="  AND  rd.id_linea		= " . $id_linea ;
	} else
	{	
		my $txt_errores = "No existe la linea para este contrato.";
		return $txt_errores;
	}	
	
	$Std::Config::debugging_digikol->ShowOnDebug('ReglaComercial.pm --> GetDatosLinea:  ' . $queryst . '<br>'); 
	my $query		= Std::Query->new($object->{'CONEXION'});
	my $query_rec =$query->queryrecord($queryst);
	
	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('id_regla',			$query_rec->{'id_regla'} );
	$object->setProperty('nombre_regla',		$query_rec->{'nombre_regla'} );
	$object->setProperty('id_puerto', 	  		$query_rec->{'id_puerto'} );
	$object->setProperty('nombre_puerto', 		$query_rec->{'nombre_puerto'} );
	$object->setProperty('id_sucursal', 	  	$query_rec->{'id_sucursal'} );
	$object->setProperty('id_linea', 			$query_rec->{'id_linea'} );
	$object->setProperty('id_item', 			$query_rec->{'id_item'} );
	$object->setProperty('item', 				$query_rec->{'item'} );
	$object->setProperty('tipo_serv', 			$query_rec->{'tipo_serv'}  );
	$object->setProperty('descrip_tipo_serv', 	$query_rec->{'descrip_tipo_serv'}  );
	$object->setProperty('formula_calculo', 	$query_rec->{'formula_calculo'}  );
	###$object->setProperty('formula', 			$query_rec->{'formula'}  );
	$object->setProperty('valor1', 				$query_rec->{'valor1'}  );
	$object->setProperty('valor2', 				$query_rec->{'valor2'}  );
	$object->setProperty('observacion_linea',	$query_rec->{'observacion'}  );
	return ;
	
}

sub getValorAcuerdoComercial () {

	my $object 		= shift;
	my $id_cliente 	= shift;
	
	my $query		= Std::Query->new($object->{'CONEXION'});
	$Std::Config::debugging_digikol->ShowOnDebug('ReglaComercial.pm --> Cliente :  ' . $id_cliente . '<br>');
	
	if ( !$id_cliente )
	{
		$id_cliente = 0;
	}
	   
	#=== Consulto x acuerdo comercial
	my $queryst="";
	$queryst.=" SELECT rc.id_regla ";
	$queryst.=" FROM isa_ac_clientes rc, isa_ac_reglas_cab c  ";
	$queryst.=" WHERE 1=1" ;
	$queryst.="  AND rc.id_regla = c.id_regla " ;
	$queryst.="  AND  rc.id_sucursal	= " . $object->getProperty('id_sucursal');
	$queryst.="  AND  rc.id_cliente		= " . $id_cliente;
	$queryst.="  AND  c.fecha_cierre	is NULL " ;
	$Std::Config::debugging_digikol->ShowOnDebug('ReglaComercial.pm --> getValorAcuerdoComercial ?? :  ' . $queryst . '<br>'); 
	my $query_rec =$query->queryrecord($queryst);
	
	if (!$query_rec->{'id_regla'})
	{
		$object->setProperty('id_regla', 		0);
		return 0;
	}

	### El cliente tiene acuerdo comercial
	my $queryst="";
	$queryst.=" SELECT formula_calculo, valor1 ";
	$queryst.=" FROM isa_ac_reglas_det ";
	$queryst.=" WHERE id_regla 			= " . $query_rec->{'id_regla'};
	$queryst.="  AND  id_sucursal		= " . $object->getProperty('id_sucursal');
	$queryst.="  AND  id_puerto			= '" . $object->getProperty('id_puerto') . "' " ;
	$queryst.="  AND  id_item			= " . $object->getProperty('id_item');
	$Std::Config::debugging_digikol->ShowOnDebug('ReglaComercial.pm --> VALOR :  ' . $queryst . '<br>'); 
	my $query_reg =$query->queryrecord($queryst);
	
	$object->setProperty('id_regla', 		$query_rec->{'id_regla'});
	$object->setProperty('formula_calculo', $query_reg->{'formula_calculo'});
	$object->setProperty('valor1', 			$query_reg->{'valor1'});
	
	return 1;
	
}

sub GetClientesRegla() {
	my $object			= shift;
	
    
	#=== Cargo el Item de Puerto
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" 	rc.id_regla, ";
	$queryst.=" 	rc.nombre_regla, ";
	$queryst.=" 	acc.id_cliente, ";
	$queryst.=" 	rc.id_sucursal, ";
	$queryst.=" 	isuc.nombre_sucursal ";
	$queryst.=" FROM isa_ac_reglas_cab rc, isa_ac_clientes acc, isa_sucursales isuc ";
	$queryst.=" WHERE rc.id_regla 			= " . $object->getProperty('id_regla');
	$queryst.="  AND  rc.id_sucursal	= isuc.id_sucursal ";
	$queryst.="  AND  rc.id_regla		= acc.id_regla ";
	$Std::Config::debugging_digikol->ShowOnDebug('ReglaComercial.pm --> GetClientesRegla:  ' . $queryst . '<br>'); 
	my $query		= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);
	my $arregloitems	= $query->getfilas();
	my $cantitems   	= $query->getcantfilas();


	return $arregloitems, $cantitems;
}

sub inicializoRegla{
	my $object = shift;

	$object->setProperty( 'id_regla',   	'' );
	$object->setProperty( 'id_sucursal',    '' );
	$object->setProperty( 'nombre_regla',   '' );
	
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

sub graboCabeceraRegla {
	my $object = shift;

	#=======================================
	# Obtengo Ultimo Nro de Regla
	#=======================================
	my $query = Std::Query->new( $object->{'CONEXION'} );

	my $id_rec       = $query->queryrecord("SELECT max(id_regla) + 1 id_regla FROM isa_ac_reglas_cab");
	my $id_regla = $id_rec->{'id_regla'};
	if ( !$id_regla ) {
		$id_regla = 1;
	}

	$object->setProperty( 'id_regla', $id_regla );

	#=======================================
	# Grabo la Cabecera de la Regla Comercial
	#=======================================
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_ac_reglas_cab ( ";
	$txtconsulta .= "   id_regla, ";
	$txtconsulta .= "   id_sucursal, ";
	$txtconsulta .= "   nombre_regla, ";
	$txtconsulta .= "   fecha_alta, ";
	$txtconsulta .= "   usuario_alta, ";
	$txtconsulta .= "   fecha_mod, ";
	$txtconsulta .= "   fecha_cierre, ";
	$txtconsulta .= "   usuario_modif, ";
	$txtconsulta .= "   observacion ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "    " . $object->getProperty('id_regla') 	. " ,";
	$txtconsulta .= "    " . $object->getProperty('id_sucursal') 	. " ,";
	$txtconsulta .= "   '" . $object->getProperty('nombre_regla') 	. "' ,";
	$txtconsulta .= "   getdate()  ,"; 		## fecha_alta
	$txtconsulta .= "   '" . $object->getProperty('usuario_alta')	. "' ,";
	$txtconsulta .= "   getdate(),"; 		## fecha_mod
	$txtconsulta .= "   NULL,"; 		 	## fecha_cierre
	$txtconsulta .= "   '',";		 		## usuario_modif
	$txtconsulta .= "   '" . $object->getProperty('observacion') 	. "' ";
	$txtconsulta .= " ) ";

	$Std::Config::debugging_digikol->ShowOnDebug('ReglaComercial.pm --> graboCabeceraRegla : *** ' . $txtconsulta . '<br>');  
	$query->ejecuta($txtconsulta);
	
}

sub actualizoCabeceraRegla {
	my $object = shift;

	
	my $query = Std::Query->new( $object->{'CONEXION'} );
	#=======================================
	# Actualizo Cabecera Regla
	#=======================================
	my $txtconsulta = "";
	$txtconsulta .= "UPDATE isa_ac_reglas_cab  ";
	$txtconsulta .= "   SET nombre_regla 	= '" .  $object->getProperty('nombre_regla')	. "' ";
	$txtconsulta .= "   ,  	fecha_mod 		= getdate() ";
	$txtconsulta .= "   , 	usuario_modif	= '" . 	$object->getProperty('usuario_modif') 	. "' ";
	$txtconsulta .= "   , 	observacion 	= '" . 	$object->getProperty('observacion') 	. "' ";
	$txtconsulta .= " WHERE ";
	$txtconsulta .= "   	id_regla 	= " . $object->getProperty('id_regla') ;
	$txtconsulta .= " AND   id_sucursal = " . $object->getProperty('id_sucursal');
	
	$Std::Config::debugging_digikol->ShowOnDebug('ReglaComercial.pm --> actualizoCabeceraRegla  : *** ' . $txtconsulta . '<br>');  
	$query->ejecuta($txtconsulta);
	
}

sub cierroRegla {
	my $object = shift;

	
	my $query = Std::Query->new( $object->{'CONEXION'} );
	#=======================================
	# Actualizo Cabecera Regla
	#=======================================
	my $txtconsulta = "";
	$txtconsulta .= "UPDATE isa_ac_reglas_cab  ";
	$txtconsulta .= "   SET fecha_cierre 		= getdate() ";
	$txtconsulta .= "   , 	usuario_modif	= '" . 	$object->getProperty('usuario_modif') 	. "' ";
	$txtconsulta .= "   , 	motivo_cierre 	= '" . 	$object->getProperty('motivo_cierre_regla') 	. "' ";
	$txtconsulta .= " WHERE ";
	$txtconsulta .= "   	id_regla 	= " . $object->getProperty('id_regla') ;
	$txtconsulta .= " AND   id_sucursal = " . $object->getProperty('id_sucursal');
	
	$Std::Config::debugging_digikol->ShowOnDebug('ReglaComercial.pm --> cierroRegla  : *** ' . $txtconsulta . '<br>');  
	$query->ejecuta($txtconsulta);
	
}

sub graboDetalleRegla {
	my $object 				= shift;
	my $query_tran			= shift;
	
	my $query = Std::Query->new( $object->{'CONEXION'} );

	my $txtconsulta = "";
	$txtconsulta .= " SELECT max(id_linea) + 1 as linea ";
	$txtconsulta .= "   FROM isa_ac_reglas_det ";
	$txtconsulta .= "  WHERE id_regla = " . $object->getProperty('id_regla');
	$txtconsulta .= "    AND id_sucursal = " 	  . $object->getProperty('id_sucursal');

	my $id_rec       = $query->queryrecord($txtconsulta);
	my $linea = $id_rec->{'linea'};
	if ( !$linea ) {
		$linea = 1;
	}
	

	#===========================================
	# Grabo la Tabla Detalle Regla
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_ac_reglas_det ( ";
	$txtconsulta .= "   id_regla, ";
	$txtconsulta .= "   id_linea, ";
	$txtconsulta .= "   id_puerto, ";
	$txtconsulta .= "   id_sucursal, ";
	$txtconsulta .= "   id_item, ";
	$txtconsulta .= "   tipo_serv, ";
	$txtconsulta .= "   formula_calculo, ";
	#$txtconsulta .= "   formula, ";
	$txtconsulta .= "   valor1, ";
	##$txtconsulta .= "   valor2, ";
	$txtconsulta .= "   observacion ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "    " . $object->getProperty('id_regla')		. " ,";
	$txtconsulta .= "    " . $linea									. " ,";
	$txtconsulta .= "   '" . $object->getProperty('id_puerto')		. "' ,";
	$txtconsulta .= "    " . $object->getProperty('id_sucursal')	. " ,";
	$txtconsulta .= "    " . $object->getProperty('id_item')		. ",";
	$txtconsulta .= "    " . $object->getProperty('tipo_serv')		. ",";
	$txtconsulta .= "   '" . $object->getProperty('formula_calculo'). "',";
	#$txtconsulta .= "   '" . $object->getProperty('formula')		. "' ,";
	$txtconsulta .= "    " . $object->getProperty('precio_unitario'). " ,";
	##$txtconsulta .= "    " . $object->getProperty('valor2')			. " ,";
	$txtconsulta .= "   '" . $object->getProperty('observaciones')	. "' ";
	$txtconsulta .= " ) ";
	$Std::Config::debugging_digikol->ShowOnDebug(' graboDetalleRegla  -> ' .	$txtconsulta . ' <br>');
	my $txt_errores = $query_tran->ejecutatran($txtconsulta);

	return $txt_errores;

}

sub updateCabeceraRegla {

	my $object 				= shift;
	my $query_tran			= shift;
	my $usuario_modif		= shift;
	
	#===========================================
	# Updeteo la cabecera de la regla
	#===========================================
	my $txtconsulta = "";

	$txtconsulta  = "UPDATE isa_ac_reglas_cab SET ";
	$txtconsulta .= "   fecha_mod 		= getdate() ";
	$txtconsulta .= "   ,usuario_modif 	= '"	. $usuario_modif . "' ";
	$txtconsulta .= " WHERE 1=1 ";
	$txtconsulta .= "    AND id_regla = " 		. $object->getProperty('id_regla')			. " ";
	$txtconsulta .= "    AND id_sucursal = " 	. $object->getProperty('id_sucursal')		. " ";
	$Std::Config::debugging_digikol->ShowOnDebug(' ** ReglaComercial.pm --> graboDetalleRegla modf cabecera :  ' .	$txtconsulta . ' <br>');
	my $txt_errores .= $query_tran->ejecutatran($txtconsulta);

	
	return $txt_errores;
	
}

sub actualizoRegla {
	my $object 				= shift;
	my $id_linea			= shift;
	my $id_puerto			= shift;
	my $id_item				= shift;
	my $tipo_serv			= shift;
	my $formula_calculo		= shift;
	###my $formula				= shift;
	my $valor1				= shift;
	my $valor2				= shift;
	my $observacion			= shift;
	my $usuario_modif		= shift;

	my $validaciones = "";
	
	if (!$valor1	 and !$valor2	 ) {
		$validaciones .= " Debe cargar al menos un valor . <br>";
	}
	
	if ( $validaciones ) {
		 return $validaciones;	
	}
	
	if ( !$valor1)
		{ $valor1 = 0.00;}
	
	if ( !$valor2)
		{ $valor2 = 0.00;}
	#===========================================
	# Actualizo Regla
	#===========================================
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= "UPDATE isa_ac_reglas_det SET ";
	$txtconsulta .= "   id_puerto 		= '" 	. $id_puerto . "' ";
	$txtconsulta .= "   ,id_item 		= "		. $id_item;
	$txtconsulta .= "   ,tipo_serv 		= "		. $tipo_serv;
	$txtconsulta .= "   ,formula_calculo= '"	. $formula_calculo . "' ";
	##$txtconsulta .= "   ,formula 		= '"	. $formula . "' ";
	$txtconsulta .= "   ,valor1 		= "		. $valor1;
	$txtconsulta .= "   ,valor2 		= "		. $valor2;
	$txtconsulta .= "   ,observacion 	= '"	. $observacion . "' ";
	$txtconsulta .= " WHERE 1=1 ";
	$txtconsulta .= "    AND id_regla = " 		. $object->getProperty('id_regla')			. " ";
	$txtconsulta .= "    AND id_sucursal = " 	. $object->getProperty('id_sucursal')		. " ";
	$txtconsulta .= "    AND id_linea = '" 		.  $id_linea	. "' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug(' ** ReglaComercial.pm -->  Actualizo Regla:  ' .	$txtconsulta . ' <br>');
	$query->ejecuta($txtconsulta);
	
	
	$txtconsulta  = "UPDATE isa_ac_reglas_cab SET ";
	$txtconsulta .= "   fecha_mod 		= getdate() ";
	$txtconsulta .= "   ,usuario_modif 	= '"	. $usuario_modif . "' ";
	$txtconsulta .= " WHERE 1=1 ";
	$txtconsulta .= "    AND id_regla = " 		. $object->getProperty('id_regla')			. " ";
	$txtconsulta .= "    AND id_sucursal = " 	. $object->getProperty('id_sucursal')		. " ";
	$Std::Config::debugging_digikol->ShowOnDebug(' ** ReglaComercial.pm -->  Actualizo Regla Cabecera :  ' .	$txtconsulta . ' <br>');
	$query->ejecuta($txtconsulta);
	
	return $validaciones;
}

sub graboClienteRegla()
{
	my $object 		= shift;
	my $id_cliente	= shift;

	## Valido que el id de cliente tenga valor
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	
	if (!$id_cliente)
		{ return "El cliente no puede ser vacío!!..";}
	
	## Valido que el cliente no esté asignado a otro acuerdo activo
	my $queryst="";
	$queryst.=" SELECT rc.id_regla, c.nombre_regla ";
	$queryst.=" FROM isa_ac_clientes rc, isa_ac_reglas_cab c  ";
	$queryst.=" WHERE 1=1" ;
	$queryst.="  AND rc.id_regla = c.id_regla " ;
	$queryst.="  AND  rc.id_sucursal	= " . $object->getProperty('id_sucursal');
	$queryst.="  AND  rc.id_cliente		= " . $id_cliente;
	$queryst.="  AND  c.fecha_cierre	is NULL " ;
	$Std::Config::debugging_digikol->ShowOnDebug('ReglaComercial.pm --> graboClienteRegla ?? :  ' . $queryst . '<br>'); 
	my $query_rec =$query->queryrecord($queryst);
	
	if ( $query_rec->{'id_regla'} )
	{
		return " El cliente ya está asignado a la regla comercial " .  $query_rec->{'nombre_regla'} . '<br>'; 
	}
	#=======================================
	# Grabo isa_ac_clientes
	#=======================================
	
	my $txtconsulta = "";
	$txtconsulta .= "INSERT INTO isa_ac_clientes ( ";
	$txtconsulta .= "   id_regla, ";
	$txtconsulta .= "   id_sucursal, ";
	$txtconsulta .= "   id_cliente ";
	$txtconsulta .= ") VALUES ( ";
	$txtconsulta .= "    " . $object->getProperty('id_regla') 		. " ,";
	$txtconsulta .= "    " . $object->getProperty('id_sucursal') 	. " ,";
	$txtconsulta .= "   '" . $id_cliente	. "' ";
	$txtconsulta .= " ) ";

	$Std::Config::debugging_digikol->ShowOnDebug('ReglaComercial.pm --> graboClienteRegla : *** ' . $txtconsulta . '<br>');  
	$query->ejecuta($txtconsulta);

}


sub GetTablaReglas() {
	my $object			= shift;
	my $action			= shift;
	my $permisos		= shift;
	
	my $queryst="";

	(my $arreglo_puertos, my $cant_puertos) = $object->GetPuertosRegla();

	
	
    my $listado_html	="";
    my $validaciones	="";

	for (my $x =0; $x<$cant_puertos; $x++)
	{
		
		$listado_html .= "<p class='titulonormalnegro'>".$arreglo_puertos->[$x]{'descripcion'}."</p>";
		
		(my $arreglo_reglas, my $cant_reglas) = $object->GetDetalleRegla($arreglo_puertos->[$x]{'id_puerto'});
	
		$listado_html .= "<table border=1 cellpadding=1 cellspacing=0 width = \"99%\">\n";
		
		
	
		#==== Header de la Columna Item
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_item');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Item');
		my $atributos=undef;
		$atributos->{'width'}='16.5%'; 
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Puerto
		##my $tag = Std::HTMLObject->new();
		##$tag->setproperty('tipo','celda');
		##$tag->setproperty('name','tit_puerto');
		##$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		##$tag->setproperty('content','Puerto');
		##my $atributos=undef;
		##$tag->setproperty('atributos',$atributos);
		##$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna tipo_servicio
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_tipo_serv');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Servicio');
		my $atributos=undef;
		$atributos->{'width'}='16.5%'; 
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna formula_calculo
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_form_calculo');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Metrica');
		my $atributos=undef;
		$atributos->{'width'}='16.5%'; 
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Valor1
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_form_valor1');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Valor');
		my $atributos=undef;
		$atributos->{'width'}='16.5%'; 
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna Valor1
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_observaciones');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Observaciones');
		my $atributos=undef;
		$atributos->{'width'}='16.5%'; 
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna acciones
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_acciones');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Acciones');
		my $atributos=undef;
		$atributos->{'width'}='16.5%'; 
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
			
		for (my $x_items=0; $x_items<$cant_reglas; $x_items++)
		{
			$listado_html .= "<tr>\n";
		
			$Std::Config::debugging_digikol->ShowOnDebug('ReglaComercial.pm --> id_linea:  ' . $arreglo_reglas->[$x_items]{'id_linea'} . '<br>'); 
			
			#==== Detalle de la Columna Item
			### Busco descripción del artículo 
			my $obj_articulo = Ope::Articulo->new($object->{'CONEXION'},$arreglo_reglas->[$x_items]{'id_sucursal'}, 
																		$arreglo_reglas->[$x_items]{'id_item'});
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','item_' . $x_items);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
			$tag->setproperty('content', $obj_articulo->getProperty('descripcion'));
			my $atributos=undef;
			$atributos->{'width'}='16.5%';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();		
			
			#==== Detalle de la Columna Puerto
			##my $tag = Std::HTMLObject->new();
			##$tag->setproperty('tipo','celda');
			##$tag->setproperty('name','puerto_' . $x_items);
			##$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
			##$tag->setproperty('content',$arreglo_reglas->[$x_items]{'nombre_puerto'});
			##my $atributos=undef;
			##$tag->setproperty('atributos',$atributos);
			##$listado_html.=$tag->gethtml();
			
			
			#==== Detalle de la Columna Tipo Servicio
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','item_' . $x_items);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
			$tag->setproperty('content', $arreglo_reglas->[$x_items]{'descrip_tipo_serv'});
			my $atributos=undef;
			$atributos->{'width'}='16.5%';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();	
	
			#==== Detalle de la Columna formula calculo
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','item_' . $x_items);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
			$tag->setproperty('content', $arreglo_reglas->[$x_items]{'formula_calculo'});
			my $atributos=undef;
			$atributos->{'width'}='16.5%';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Detalle de la Columna valor 1 
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','valor1_' . $x_items);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
			$tag->setproperty('content', $arreglo_reglas->[$x_items]{'valor1'});
			my $atributos=undef;
			$atributos->{'width'}='16.5%';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
					
			#==== Detalle de la Columna Observaciones
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','observaciones_' . $x_items);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
			$tag->setproperty('content',$arreglo_reglas->[$x_items]{'observacion'});
			my $atributos=undef;
			$atributos->{'width'}='16.5%';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();			
					
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','acciones_' . $x_items);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
			$tag->setproperty('content', $object->getBotoneraReglas('', $permisos, $arreglo_reglas->[$x_items]{'id_linea'}));
			my $atributos=undef;
			$atributos->{'width'}='16.5%';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
		$listado_html .= "</tr>\n";
		}

		#==== Imprimo Fila Final
		if ($cant_reglas == 0)
		{
			#==== Operación sin ítems
		$listado_html .= "<tr>\n";
	
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','no_hay_items');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
			$tag->setproperty('content','Este Acuerdo comercia aún no tiene reglas.');
			my $atributos=undef;
			$atributos->{'colspan'}='4';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
		$listado_html .= "</tr>\n";
		}
		else
		{
			$listado_html .= "<tr>\n";
	
			
			#====  Pie de la Columna Puerto
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_puerto');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;			
			$atributos->{'width'}='133';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
			#====  Pie de la Columna item
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_item');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;			
			$atributos->{'width'}='133';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#====  Pie de la Columna tipo servicio
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_tipo_servicio');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;			
			$atributos->{'width'}='133';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
	
			#==== Pie de la Columna Formula de calculo
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_formula');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;			
			$atributos->{'width'}='133';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
			#==== Pie de la Columna valor1
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_valor1');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;			
			$atributos->{'width'}='133';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
			#==== Pie de la Columna Acciones
			my $tag = Std::HTMLObject->new();
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','fin_acciones');
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
			$tag->setproperty('content','');
			my $atributos=undef;			
			$atributos->{'width'}='133';
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
	
		$listado_html .= "</tr>\n";
		}

		$listado_html .= "</table>\n";
	
	}
	
		return $listado_html, $validaciones;
}

sub GetTablaClientesRegla() {
	my $object			= shift;
	my $permisos		= shift;
	
	
	my $queryst="";

	
	(my $arreglo_clientes, my $cant_clientes) = $object->GetClientesRegla();
	
    my $listado_html	="";
    my $validaciones	="";

    $listado_html .= "<table border=1 cellpadding=1 cellspacing=1 width = \"99%\">\n";
    
	#==== Header de la Columna Cliente
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cliente');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Clientes');
	my $atributos=undef;
	$atributos->{'colspan'}='4';
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	
	#==== Header de la Columna acciones
	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Acciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
		
    for (my $x_items=0; $x_items<$cant_clientes; $x_items++)
	{
        $listado_html .= "<tr>\n";
	
		my $clienteaux = Ope::Cliente->new($object->{'CONEXION'}, 	$arreglo_clientes->[$x_items]{'id_sucursal'},
																	$arreglo_clientes->[$x_items]{'id_cliente'});
		#==== Detalle de la Columna Cliente
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','id_cliente' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChicoResaltado);
		$tag->setproperty('content',$clienteaux->getProperty('descripcion') );
		my $atributos=undef;
		$atributos->{'colspan'}='4';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		
				
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones_' . $x_items);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content', $object->getBotoneraCliente(	$arreglo_clientes->[$x_items]{'id_sucursal'},
																	$arreglo_clientes->[$x_items]{'id_cliente'},
																	$permisos));
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
	}

   #==== Imprimo Fila Final
   if ($cant_clientes == 0)
   	{
		#==== Operación sin ítems
	   $listado_html .= "<tr>\n";

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','no_hay_clientes');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
		$tag->setproperty('content','Este Acuerdo comercial todavía no tiene clientes asociados.');
		my $atributos=undef;
		$atributos->{'colspan'}='5';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
   	}
   else
	{
        $listado_html .= "<tr>\n";

		#====  Pie de la Columna Cliente
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_cliente');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$atributos->{'colspan'}='4';
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna Acciones
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_acciones');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
	}

   $listado_html .= "</table>\n";

   return $listado_html, $validaciones;
}

sub getBotoneraReglas() {
	my $object 			= shift;
	my $tipo 			= shift;
	my $permisos		= shift;
	my $id_linea		= shift;
	

	my $txt_botonera="";

	###  Agregar
	my $tagimgadd	= Std::HTMLObject->new();
	$tagimgadd->setproperty('tipo','img');
	$tagimgadd->setproperty('name','img_add');
	$tagimgadd->setproperty('alt','Agregar Regla');

	my $tagimgaddinhab	= Std::HTMLObject->new();
	$tagimgaddinhab->setproperty('tipo','img');
	$tagimgaddinhab->setproperty('name','img_add_inhab');
	$tagimgaddinhab->setproperty('alt','No se puede agregar Regla');
	
	###  Asociar Cliente
	my $tagimgasoc	= Std::HTMLObject->new();
	$tagimgasoc->setproperty('tipo','img');
	$tagimgasoc->setproperty('name','img_asoc');
	$tagimgasoc->setproperty('alt','Asociar Cliente');

	my $tagimgasocinhab	= Std::HTMLObject->new();
	$tagimgasocinhab->setproperty('tipo','img');
	$tagimgasocinhab->setproperty('name','img_add_inhab');
	$tagimgasocinhab->setproperty('alt','No se puede Aociar un cliente');
	
	my $tagimgedit 	= Std::HTMLObject->new();
	$tagimgedit->setproperty('tipo','img');
	$tagimgedit->setproperty('name','img_edit');
	$tagimgedit->setproperty('alt','Editar Item');

	my $tagimgeditinhab	= Std::HTMLObject->new();
	$tagimgeditinhab->setproperty('tipo','img');
	$tagimgeditinhab->setproperty('name','img_edit_inhab');
	$tagimgeditinhab->setproperty('alt','No se puede editar el Item');
	
	### Seteo imagen para el boton Ver o Consultar
	my $tagimgview	= Std::HTMLObject->new();
	$tagimgview->setproperty('tipo','img');
	$tagimgview->setproperty('name','img_view');

	
	my $atributos=undef;

	if ($tipo eq "GRANDE")
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgadd->setproperty('src',$Std::Theme::botonaagregarreglagde);
			$tagimgaddinhab->setproperty('src',$Std::Theme::botonaagregarreglagdeinhab);
			$tagimgasoc->setproperty('src',$Std::Theme::botonasociarclientegde);
			$tagimgasocinhab->setproperty('src',$Std::Theme::botonasociarclientegdeinhab);
			
		}
	else
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgview->setproperty('src',$Std::Theme::botonconsultar);
			$tagimgedit->setproperty('src',$Std::Theme::botoneditar);
			$tagimgeditinhab->setproperty('src',$Std::Theme::botoneditarinhab);
			
		}

	$tagimgadd->setproperty('atributos',$atributos);
	$tagimgaddinhab->setproperty('atributos',$atributos);
	$tagimgasoc->setproperty('atributos',$atributos);
	$tagimgasocinhab->setproperty('atributos',$atributos);
	$tagimgview->setproperty('atributos',$atributos);
	$tagimgedit->setproperty('atributos',$atributos);
	$tagimgeditinhab->setproperty('atributos',$atributos);
	

	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txt_botonera.="	<tr>\n";

	if ($tipo eq "GRANDE")
		{
		# Armo celda de Agregar
		my $linktag = Std::HTMLObject->new();
		$linktag->setproperty('tipo', 'link');
		$linktag->setproperty('name', 'linkagregar');
		$linktag->setproperty('href', $Ope::Config::cgireglas . "?action=altaregla&id_regla=" . $object->getProperty('id_regla') . 
																		'&id_sucursal=' . $object->getProperty('id_sucursal'));
		$linktag->setproperty('content',$tagimgadd->gethtml());
		my $atributos=undef;
		$linktag->setproperty('atributos',$atributos);

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','agregar');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		if  (($object->getProperty('fecha_cierre') eq '01-01-1900' or  !$object->getProperty('fecha_cierre')) and $permisos->tienepermiso('alta'))
			{
				$tag->setproperty('content',$linktag->gethtml());
			 }
		else
			{$tag->setproperty('content',$tagimgaddinhab->gethtml());}
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$txt_botonera.=$tag->gethtml();
		
		# Armo celda de Asociar
		my $linktag = Std::HTMLObject->new();
		$linktag->setproperty('tipo', 'link');
		$linktag->setproperty('name', 'linkasociar');
		$linktag->setproperty('href', $Ope::Config::cgireglas . "?action=altacliente&id_regla=" . $object->getProperty('id_regla') . 
																		'&id_sucursal=' . $object->getProperty('id_sucursal'));
		$linktag->setproperty('content',$tagimgasoc->gethtml());
		my $atributos=undef;
		$linktag->setproperty('atributos',$atributos);

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','asociar');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		if ( $permisos->tienepermiso('alta') and !$object->getProperty('fecha_cierre'))
			{$tag->setproperty('content',$linktag->gethtml());
		} else
			{ $tag->setproperty('content',$tagimgasocinhab->gethtml());}
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$txt_botonera.=$tag->gethtml();
	} else 
	{
		# Armo celda de Visualizacion
		my $linktag = Std::HTMLObject->new();
		$linktag->setproperty('tipo', 'link');
		$linktag->setproperty('name', 'linkview');
		$linktag->setproperty('href', $Ope::Config::cgireglas. "?action=view_regla&id_regla=" . $object->getProperty('id_regla') . 
															"&id_sucursal=" . $object->getProperty('id_sucursal') .
															 "&id_linea=" . $id_linea);
		
		$linktag->setproperty('content',$tagimgview->gethtml());
		my $atributos=undef;
		$linktag->setproperty('atributos',$atributos);

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','ver');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content',$linktag->gethtml());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$txt_botonera.=$tag->gethtml();
		
		# Armo celda de Edicion
		my $linktag = Std::HTMLObject->new();
		$linktag->setproperty('tipo', 'link');
		$linktag->setproperty('name', 'linedit');
		$linktag->setproperty('href', $Ope::Config::cgireglas. "?action=edit_regla&id_regla=" . $object->getProperty('id_regla') .
															"&id_sucursal=" . $object->getProperty('id_sucursal') .
															 "&id_linea=" . $id_linea);
		$linktag->setproperty('content',$tagimgedit->gethtml());													 
		my $atributos=undef;
		$linktag->setproperty('atributos',$atributos);

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','editar');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		if ( $permisos->tienepermiso('modificacion'))
			{$tag->setproperty('content', $linktag->gethtml());
		} else
			{ $tag->setproperty('content',$tagimgeditinhab->gethtml());}
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$txt_botonera.=$tag->gethtml();
	}
	
	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}

sub getBotonera {
	my $object 			= shift;
	my $permisos		= shift;
	my $botoneraparam 	= shift;

	my $txtbotonera="";

   	my $cgiaux=$Seg::Config::cgiabmgen;
	
	$Std::Config::debugging_digikol->ShowOnDebug("En botonera <br>");
	
	if ($botoneraparam eq "FULL")
	    {
		$txtbotonera.="<table width=\"0\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
		$txtbotonera.=" <tr> \n";
		
	 	
		
		# Acción alta
		if (!$permisos->tienepermiso('alta'))
			{$txtbotonera.="  <td><img src=\"" . $Seg::Config::botonagregarnohabilit . "\" width=\"100\" border=\"0\" alt=\"No se puede agregar\"></td>\n";}
		else
			{$txtbotonera.="  <td><a href=\"" . $Ope::Config::cgireglas . "?action=alta\"><img src=\"" . $Seg::Config::botonagregargde . "\" width=\"100\" border=\"0\" alt=\"Agregar\"></a></td>\n";}
		# Acción modificación
		if (!$permisos->tienepermiso('modificacion'))
			{$txtbotonera.="  <td><img src=\"" . $Seg::Configbotoneditargdeinhab. "\" width=\"100\" border=\"0\" alt=\"No se puede modificar\"></td>\n";}
		else
			{$txtbotonera.="  <td><a href=\"" .$Ope::Config::cgireglas . "?action=edit&id_sucursal=" . $object->getProperty('id_sucursal') 
													. "&id_item=" . $object->getProperty('id_item') . " \"><img src=\"" . $Seg::Config::botoneditargde . "\" width=\"100\" border=\"0\" alt=\"Editar\"></a></td>\n";}
		# Acción baja
		if (!$permisos->tienepermiso('baja'))
			{$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneliminargdeinhab . "\" width=\"100\" border=\"0\" alt=\"No se puede eliminar\"></td>\n";}
		else
			{$txtbotonera.="  <td><a href=\"javascript:eliminaentidad('" . $object->getProperty('id_item') . "','" . $object->getProperty('descripcion') . "','" . 
												$Ope::Config::cgireglas . "?action=delete&id_sucursal=" . $object->getProperty('id_sucursal')  . 
												"&id_item=" . $object->getProperty('id_item') . "');\"><img src=\"" . $Seg::Config::botoneliminargde . "\" height=\"25\" border=\"0\" alt=\"Eliminar\"></a></td>\n";}
		# Acción consulta
		$txtbotonera.="  <td><a href=\"" . $Ope::Config::cgireglas . "?action=consulta\"><img src=\"" . $Seg::Config::botonconsultargde . "\" width=\"100\" border=\"0\" alt=\"Consultar\"></a></td>\n";
		$txtbotonera.="  <td><a href=\"javascript:window.print();\"><img src=\"" . $Seg::Config::botonimprimirgde . "\" width=\"100\" border=\"0\"></a></td>\n";
		$txtbotonera.=" </tr>\n";
		$txtbotonera.="</table>\n";
	    }
	elsif ($botoneraparam eq "INICIAL")
	    {	    	
		
		$Std::Config::debugging_digikol->ShowOnDebug("voy por la botonera inicial <br>");$Std::Config::debugging_digikol->ShowOnDebug("voy por la botonera inicial <br>");
		$txtbotonera.="<table width=\"0\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
		$txtbotonera.=" <tr> \n";

	 	 
		$txtbotonera.="  <td><a href=\"" .  $Ope::Config::cgireglas . "?action=alta\"\"><img src=\"" . $Seg::Config::botonagregargde . "\" width=\"100\" border=\"0\" alt=\"Agregar\"></a></td>\n";
		$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneditargdeinhab . "\" width=\"100\" border=\"0\" alt=\"Editar\"></td>\n";
		$txtbotonera.="  <td><img src=\"" . $Seg::Config::botoneliminargdeinhab . "\" height=\"25\" border=\"0\" alt=\"Eliminar\"></td>\n";
		$txtbotonera.="  <td><a href=\"" .   $Ope::Config::cgireglas . "?action=consulta\"><img src=\"" . $Seg::Config::botonconsultargde . "\" width=\"100\" border=\"0\" alt=\"Consultar\"></a></td>\n";
		$txtbotonera.="  <td><a href=\"javascript:window.print();\"><img src=\"" . $Seg::Config::botonimprimirgde . "\" width=\"100\" border=\"0\"></a></td>\n";
		$txtbotonera.=" </tr>\n";
		$txtbotonera.="</table>\n";
	    }

	return $txtbotonera;
}

sub borroClienteRegla()
{
	my $object 			= shift;
	my $id_cliente		= shift;
	
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	my $txtconsulta = "";
	$txtconsulta .= " DELETE FROM isa_ac_clientes ";
	$txtconsulta .= " WHERE id_regla = "  . $object->getProperty('id_regla');
	$txtconsulta .= " AND id_sucursal = " . $object->getProperty('id_sucursal');
	$txtconsulta .= " AND id_cliente = '" . $id_cliente . "' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug("Borro Cliente: " . $txtconsulta . "<br>");
	$query->ejecuta($txtconsulta);

	return;

}

sub getBotoneraCliente() {
	my $object 			= shift;
	my $id_sucursal		= shift;
	my $id_cliente		= shift;
	my $permisos		= shift;
	my $tipo			= shift;

	my $txt_botonera="";

	my $tagimgdelete	= Std::HTMLObject->new();
	$tagimgdelete->setproperty('tipo','img');
	$tagimgdelete->setproperty('name','img_delete');
	$tagimgdelete->setproperty('alt','Eliminar Cliente');

	my $tagimgdeleteinhab	= Std::HTMLObject->new();
	$tagimgdeleteinhab->setproperty('tipo','img');
	$tagimgdeleteinhab->setproperty('name','img_delete_inhab');
	$tagimgdeleteinhab->setproperty('alt','No se puede eliminar el cliente');

	
	my $atributos=undef;
	if ($tipo eq "GRANDE")
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgdelete->setproperty('src',$Std::Theme::botoneliminargde);
			$tagimgdeleteinhab->setproperty('src',$Std::Theme::botoneliminargdeinhab);
			
		}
	else
		{
			$atributos->{'height'}='25';
			$atributos->{'border'}='0';

			$tagimgdelete->setproperty('src',$Std::Theme::botoneliminar);
			$tagimgdeleteinhab->setproperty('src',$Std::Theme::botoneliminarinhab);
			
		}

	$tagimgdelete->setproperty('atributos',$atributos);
	
	$txt_botonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\">\n";
	$txt_botonera.="	<tr>\n";

	# Armo celda de Eliminacion
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkdelete');
	$linktag->setproperty('href', "javascript:elimina('el cliente ','" . 
						$Ope::Config::cgireglas . "?action=deletecliente&id_regla=" . 
						$object->getProperty('id_regla') . "&id_sucursal=" . $id_sucursal . "&id_cliente=" . $id_cliente . "');");
	$linktag->setproperty('content',$tagimgdelete->gethtml());					
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','borrar');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	if ( $permisos->tienepermiso('baja'))
		{$tag->setproperty('content', $linktag->gethtml());
	} else
		{ $tag->setproperty('content',$tagimgdeleteinhab->gethtml());}
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txt_botonera.=$tag->gethtml();
	$txt_botonera.="	</tr>\n";
	$txt_botonera.="</table>\n";

	return $txt_botonera;
}
sub getDatosFromCod {
	my $object       = shift;
	my $cod_cliente = shift;
	my $id_sucursal	= shift;
	

	if (!$id_sucursal)
		{ $id_sucursal = $object->getProperty('id_sucursal'); }
		
	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $id_sucursal);
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" " . $Tango::Config::campo_id_cliente . " as id_cliente, ";
	$queryst.=" " . $Tango::Config::campo_desc_cliente . " as nombre_cliente, ";
	$queryst.=" " . $Tango::Config::campo_cod_cliente . " as COD_CLIENT ";
	$queryst.=" FROM "  . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaclientes . " ";
	$queryst.=" WHERE " . $Tango::Config::campo_cod_cliente . " = '" . $cod_cliente . "' ";

	$Std::Config::debugging_digikol->ShowOnDebug('Query Clientes GetDatosFromCod: ' . $queryst . '<br>');

	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty( 'codigo',		   		$query_rec->{'id_cliente'} );
	$object->setProperty( 'descripcion', 	  	$query_rec->{'nombre_cliente'} );
	$object->setProperty( 'COD_CLIENT',		 	$query_rec->{'COD_CLIENT'} );

	return 1;
}

sub comboEstadoReglas{

	my $object	= shift;
	my $campo	= shift;
	
	
	my $comboregla= Std::ComboOpciones->new($campo, 'A');
	
	$comboregla->addopcion('A','Activos');
	$comboregla->addopcion('I','Inactivos');
	$comboregla->addopcion('T','Todos');

	return $comboregla;
}

sub deleteReglaLineas {
	
	my $object 		= shift;
	my $query_tran	= shift;
	
	my $txtconsulta   = ""; 
	$txtconsulta   .= "DELETE FROM isa_ac_reglas_det  "; 
	$txtconsulta   .= "  WHERE id_regla = " .$object->getProperty('id_regla')." and id_item = '".$object->getProperty('id_item')."'  ";
		
	$Std::Config::debugging_digikol->ShowOnDebug(' delete_reglas -> ' .	$txtconsulta . ' <br>');

	my $txt_errores = $query_tran->ejecutatran($txtconsulta);

	return $txt_errores;
}


sub getValorRegla () {
	my $object			= shift;
	my $id_item			= shift;
	my $id_puerto		= shift;
	my $tipo_serv		= shift;
	my $formula_calculo	= shift;
	
	my $query= Std::Query->new($object->{'CONEXION'});
	my $queryst="";
	$queryst.=" SELECT valor1, observacion, tipo_serv, formula_calculo
				FROM isa_ac_reglas_det
				WHERE id_regla = " .$object->getProperty('id_regla')." and id_item = '".$id_item."' and id_puerto = '".$id_puerto."' and tipo_serv = '".$tipo_serv."' and formula_calculo = '".$formula_calculo."'  ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('valor regla comercial  -> ' .	$queryst . ' <br>');
	
	my $q_rec 	  	= $query->queryrecord($queryst);
	my $valor 		= $q_rec->{'valor1'};	
	my $observacion = $q_rec->{'observacion'};	
	
	return $valor,$observacion;
	
}


sub getTipoForm () {
	my $object		= shift;
	my $id_item		= shift;
	
	my $query= Std::Query->new($object->{'CONEXION'});
	my $queryst="";
	$queryst.=" SELECT distinct tipo_serv, formula_calculo
				FROM isa_ac_reglas_det
				WHERE id_regla = " .$object->getProperty('id_regla')." and id_item = '".$id_item."'  ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('valor regla comercial  -> ' .	$queryst . ' <br>');
	
	my $q_rec 	  	= $query->queryrecord($queryst);
	my $tipo_serv 		= $q_rec->{'tipo_serv'};	
	my $formula_calculo = $q_rec->{'formula_calculo'};	
	
	return $tipo_serv,$formula_calculo;
	
}

1;
